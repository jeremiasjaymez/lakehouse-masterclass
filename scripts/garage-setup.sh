#!/usr/bin/env bash
#
# garage-setup.sh — dejar Garage listo para el curso (opcional, ver Lab 1).
#
# Lo que con RustFS hacés en la consola web, en Garage es CLI. Cuatro pasos:
#   1. layout:  decirle al cluster cuánto disco aporta este nodo
#   2. clave:   importar una clave de acceso fija (para que el curso sea reproducible)
#   3. buckets: bronze, silver y gold
#   4. permisos: en Garage una clave no ve ningún bucket hasta que se lo das
#
#   docker compose -f docker-compose.garage.yml up -d
#   ./scripts/garage-setup.sh
#
# Se puede correr más de una vez.

set -euo pipefail

# Claves de demo con el formato que exige Garage (GK + 24 hex / 64 hex).
# Igual que admin/password: no son secretos reales.
KEY_ID="GK0123456789abcdef01234567"
SECRET="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"

# RUST_LOG=warn: sin esto, el CLI imprime cada conexión interna del cluster.
g() { docker exec -e RUST_LOG=warn garage /garage "$@"; }

echo "▸ Esperando a Garage..."
for _ in $(seq 1 30); do g status >/dev/null 2>&1 && break; sleep 1; done
g status >/dev/null 2>&1 || { echo "✗ Garage no responde. ¿Corriste docker compose -f docker-compose.garage.yml up -d?" >&2; exit 1; }

echo "▸ 1/4 Layout (1 nodo, 1 GB)"
if g status | grep -q "NO ROLE ASSIGNED"; then
    NODE_ID=$(g status | awk '/HEALTHY NODES/{getline; getline; print $1}')
    g layout assign -z laptop -c 1G "$NODE_ID" >/dev/null
    g layout apply --version 1 >/dev/null
fi
echo "  ✓ nodo con rol asignado"

echo "▸ 2/4 Clave de acceso"
g key info "$KEY_ID" >/dev/null 2>&1 || g key import --yes -n curso "$KEY_ID" "$SECRET" >/dev/null
echo "  ✓ $KEY_ID"

echo "▸ 3/4 y 4/4 Buckets y permisos"
for b in bronze silver gold; do
    g bucket info "$b" >/dev/null 2>&1 || g bucket create "$b" >/dev/null
    g bucket allow --read --write --owner "$b" --key "$KEY_ID" >/dev/null
    echo "  ✓ $b"
done

echo
echo "Garage listo en http://localhost:3900"
echo "  access key: $KEY_ID"
echo "  secret key: $SECRET"

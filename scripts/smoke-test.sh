#!/usr/bin/env bash
#
# smoke-test.sh — correr el curso entero sin manos y verificar cada checkpoint.
#
# Es el runbook del alumno (docs/docs/appendix/student-runbook.md) automatizado:
# mismos scripts, mismo orden, y para cada uno chequea el texto que el runbook
# dice que tenés que ver. Si termina en verde, el material funciona.
#
#   ./scripts/smoke-test.sh            # pide confirmación (resetea el estado derivado)
#   ./scripts/smoke-test.sh --yes      # sin preguntar (lo que usa CI)
#   ./scripts/smoke-test.sh --no-ai    # saltear los bloques de Ollama aunque esté corriendo
#
# Los bloques de IA (Labs 9 y 11) corren solo si Ollama responde en :11434 con los
# dos modelos bajados. Terraform no se corre acá: lo valida su propio workflow de CI.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

ASSUME_YES=false
WITH_AI=auto
for arg in "$@"; do
    case "$arg" in
        --yes|-y) ASSUME_YES=true ;;
        --no-ai)  WITH_AI=false ;;
        --help|-h) sed -n '3,14p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "Opción desconocida: $arg (probá --help)" >&2; exit 2 ;;
    esac
done

if [[ -t 1 ]]; then
    BOLD=$'\033[1m'; DIM=$'\033[2m'; RED=$'\033[31m'
    GREEN=$'\033[32m'; YELLOW=$'\033[33m'; RESET=$'\033[0m'
else
    BOLD=''; DIM=''; RED=''; GREEN=''; YELLOW=''; RESET=''
fi

LOGS="$REPO_ROOT/.smoke-logs"
rm -rf "$LOGS" && mkdir -p "$LOGS"
PASSED=0
START=$(date +%s)

block() { echo; echo "${BOLD}▸ $*${RESET}"; }
die()   { echo "${RED}✗ $*${RESET}" >&2; exit 1; }

# check "<descripción>" "<texto que tiene que aparecer>" <comando...>
# Corre el comando, guarda la salida en .smoke-logs/ y exige que aparezca el texto.
# El texto es el mismo que el runbook le pide al alumno que mire.
check() {
    local desc="$1" expected="$2"; shift 2
    local log="$LOGS/$(printf '%02d' $((PASSED + 1)))-$(echo "$desc" | tr -cs 'a-zA-Z0-9' '-' | cut -c1-40).log"
    local t0=$SECONDS
    printf "  %-58s " "$desc"
    if "$@" >"$log" 2>&1 && grep -qF -- "$expected" "$log"; then
        echo "${GREEN}✓${RESET} ${DIM}$((SECONDS - t0))s${RESET}"
        PASSED=$((PASSED + 1))
    else
        echo "${RED}✗${RESET}"
        echo
        echo "${RED}Se esperaba ver:${RESET} $expected"
        echo "${DIM}--- últimas 25 líneas de $log ---${RESET}"
        tail -25 "$log"
        exit 1
    fi
}

# ── Prerrequisitos ────────────────────────────────────────────────────────────
block "Prerrequisitos"
command -v docker >/dev/null || die "Falta Docker (Lab 0)."
docker info >/dev/null 2>&1   || die "Docker no está corriendo."
command -v uv >/dev/null      || die "Falta uv (Lab 0)."
java -version >/dev/null 2>&1 || die "Falta Java 17 (Spark lo necesita). Ver Lab 0."
[[ -x .venv/bin/python ]]     || uv sync --quiet
PY=(.venv/bin/python)
# Sin el venv activado, los workers de Spark lanzan el `python3` del sistema y
# Spark corta con PYTHON_VERSION_MISMATCH. El alumno activa el venv; acá lo fijamos.
export PYSPARK_PYTHON="$REPO_ROOT/.venv/bin/python"
echo "  ${GREEN}✓${RESET} docker, uv, java y .venv"

if [[ "$WITH_AI" == auto ]]; then
    if curl -sf http://localhost:11434/api/tags 2>/dev/null | grep -q nomic-embed-text:v1.5 && curl -sf http://localhost:11434/api/tags | grep -q llama3.1:8b; then
        WITH_AI=true
    else
        WITH_AI=false
    fi
fi
$WITH_AI && echo "  ${GREEN}✓${RESET} Ollama con modelos: se corren los bloques de IA" \
         || echo "  ${YELLOW}!${RESET} Sin Ollama: se saltean los bloques de IA (Labs 9 y 11)"

if ! $ASSUME_YES; then
    echo
    echo "Esto ${BOLD}resetea el estado derivado${RESET} (tablas, ramas de Nessie, secretos de Vault)"
    echo "con scripts/reset-environment.sh. Los buckets, jars y modelos se preservan."
    read -r -p "¿Seguimos? [s/N] " respuesta
    [[ "$respuesta" =~ ^[sSyY]$ ]] || { echo "Cancelado."; exit 0; }
fi

# ── Bloque 0: entorno limpio ─────────────────────────────────────────────────
block "Bloque 0 — Entorno limpio"
check "reset-environment.sh deja Nessie solo con main" "Nessie tiene solo la rama 'main'" \
    ./scripts/reset-environment.sh --yes

check "Lab 0: Spark + Java andan, jars cacheados"   "Spark OK" "${PY[@]}" src/spark/01_test_spark.py

# El Lab 1 crea los buckets a mano desde la consola; acá lo hacemos por código.
check "Buckets bronze / silver / gold" "buckets ok" "${PY[@]}" - <<'PY'
import boto3
s3 = boto3.client("s3", endpoint_url="http://localhost:9000",
                  aws_access_key_id="admin", aws_secret_access_key="password")
existentes = {b["Name"] for b in s3.list_buckets()["Buckets"]}
for b in ["bronze", "silver", "gold"]:
    if b not in existentes:
        s3.create_bucket(Bucket=b)
print("buckets ok")
PY

# ── Bloque 1: storage y table format (Labs 1 y 2) ────────────────────────────
block "Bloque 1 — Storage y table format (Labs 1 y 2)"
check "Lab 1: subir y bajar people.csv"            "Archivo descargado correctamente." "${PY[@]}" src/storage/test_storage.py
check "Lab 2: crear tabla Iceberg (15 filas)"       "creada con 15 filas"               "${PY[@]}" src/spark/02_create_people_table.py
check "Lab 2: DuckDB lee por ruta"                  "Tabla leída correctamente: 15 filas" "${PY[@]}" src/duckdb/01_read_people_table.py
check "Lab 2: segundo snapshot"                     "Filas insertadas correctamente."   "${PY[@]}" src/spark/03_insert_people_table.py
check "Lab 2: hay 2 snapshots"                      "[2 rows"                           "${PY[@]}" src/duckdb/02_read_snapshot_version.py
check "Lab 2: time travel al snapshot viejo"        "[15 rows"                          "${PY[@]}" src/duckdb/03_read_people_table_as_version.py

# ── Bloque 2: catálogo (Lab 3) ───────────────────────────────────────────────
block "Bloque 2 — Catálogo versionado (Lab 3)"
check "Lab 3: crear ramas dev / staging / prod"     "staging"                           "${PY[@]}" src/nessie/01_create_branches.py
check "Lab 3: misma tabla, dos contenidos"          "Jeremias DEV"                      "${PY[@]}" src/spark/04_nessie_commit_dev.py
check "Lab 3: leer la rama dev"                     "Renata"                            "${PY[@]}" src/spark/08_read_iceberg_nessie_people.py
check "Lab 3: merge dev -> staging"                  "Merged dev"                        "${PY[@]}" src/nessie/02_merge_dev_to_staging.py

# ── Bloque 3: compute (Lab 4) ────────────────────────────────────────────────
block "Bloque 3 — Compute (Lab 4)"
check "Lab 4: Spark lee bronze desde Nessie"       "Renata"                            "${PY[@]}" src/spark/06_read_iceberg_people.py
check "Lab 4: ETL bronze -> silver"                  "Tabla silver_people creada con 15 filas" "${PY[@]}" src/spark/07_etl_bronze_to_silver.py
check "Lab 4: DuckDB descubre tablas por nombre"    "nessie.silver.people"              "${PY[@]}" src/duckdb/05_attach_nessie_catalog.py

# ── Bloque 4: orquestación (Lab 5) ───────────────────────────────────────────
block "Bloque 4 — Orquestación (Lab 5)"
check "Lab 5: tests de Dagster"                     "passed" \
    bash -c "cd lakehouse_dagster && uv run --extra dev pytest -q"
check "Lab 5: bronze -> silver -> gold -> Iceberg"     "nessie.gold.people escrita: 15 filas" \
    bash -c "cd lakehouse_dagster && uv run dagster asset materialize -m lakehouse_dagster.definitions --select bronze_people,silver_people,gold_people,gold_people_iceberg"
check "Lab 5: DuckDB ve el gold que escribió Dagster" "nessie.gold.people"           "${PY[@]}" src/duckdb/05_attach_nessie_catalog.py

# ── Bloque 5: secretos (Lab 6) ───────────────────────────────────────────────
block "Bloque 5 — Secretos (Lab 6)"
export VAULT_ADDR=http://localhost:8200 VAULT_TOKEN=root
check "Lab 6: leer credenciales de Vault"           "access_key"                        "${PY[@]}" src/vault/read_secrets.py
check "Lab 6: Spark con credenciales de Vault"      "15 filas leídas usando credenciales de Vault" "${PY[@]}" src/spark/09_spark_with_vault.py
check "Lab 6: asset de Dagster que usa Vault"       "RUN_SUCCESS" \
    bash -c "cd lakehouse_dagster && uv run dagster asset materialize -m lakehouse_dagster.definitions --select s3_connectivity_check"

# ── Bloques 6 y 7: IA (Labs 9 y 11) ──────────────────────────────────────────
if $WITH_AI; then
    block "Bloques 6 y 7 — IA y RAG (Labs 9 y 11)"
    check "Lab 9: embeddings locales"               "Embeddings generados para 15 filas" "${PY[@]}" src/ai/generate_embeddings.py
    check "Lab 9: embeddings como columna Iceberg"  "embedding"                         "${PY[@]}" src/spark/10_save_embeddings_iceberg.py
    check "Lab 9: asset de IA en Dagster"           "RUN_SUCCESS" \
        bash -c "cd lakehouse_dagster && uv run dagster asset materialize -m lakehouse_dagster.definitions --select bronze_people,silver_people_embeddings"
    # El text-to-SQL (Lab 9) no se chequea a propósito: el LLM a veces genera SQL
    # malo, y el lab lo enseña como parte de la lección. Un check ahí sería ruido.
    check "Lab 11: indexar la documentación"        "Tabla gold_knowledge_chunks guardada" "${PY[@]}" src/spark/13_save_rag_index_iceberg.py
    check "Lab 11: responder con fuentes"           "lab-03-nessie.md" \
        "${PY[@]}" src/spark/14_rag_answer_from_iceberg.py "¿En qué lab se configura Nessie?"
fi

echo
echo "${GREEN}${BOLD}✓ ${PASSED} checkpoints en verde${RESET} en $(( $(date +%s) - START ))s."
$WITH_AI || echo "${DIM}  (IA salteada: levantá Ollama con llama3.1:8b y nomic-embed-text:v1.5 para cubrirla)${RESET}"
echo "${DIM}  Logs de cada paso en .smoke-logs/${RESET}"

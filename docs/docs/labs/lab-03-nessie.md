# LAB 3 - Nessie: Catálogo y Versionado de Datos

Objetivo: instalar y ejecutar Project Nessie, crear ramas, hacer commits y merges, y conectar el catálogo con Iceberg.

## ¿Por qué Nessie?

Iceberg te resuelve la tabla individual, pero ¿cómo coordinás cambios entre tablas? ¿Cómo probás un ETL en una "rama" sin romper producción? **Project Nessie** trae el modelo de Git al catálogo de datos: branches, commits, merges, rollback atómico multi-tabla. Es la diferencia entre "subo a prod y rezo" y "merge a main solo cuando los tests pasan". Open-source y self-hostable, es una alternativa neutral a catálogos propietarios como Unity Catalog.

## Objetivo del lab

- Levantar Nessie localmente con Docker.
- Crear ramas (dev, staging, prod).
- Hacer commits y merges de datos.
- Integrar Nessie con Iceberg.
- Entender cómo versionar datos como código.

## Prerrequisitos

- LAB 0 (setup global)
- LAB 1 (MinIO)
- LAB 2 (Iceberg)
- Docker funcionando
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

Vamos a levantar Nessie usando Docker y luego interactuar con su API REST.

### PASO 1 - Crear archivo docker-compose para Nessie

**En la raíz del proyecto**

```text
docker-compose.nessie.yml
```

### PASO 2 - Levantar Nessie

```bash
docker compose -f docker-compose.nessie.yml up -d
```

**Ver logs**

```bash
docker logs -f nessie
```

**Esperar hasta ver**

```text
Listening on: http://0.0.0.0:19120
```

### PASO 3 - Validar que Nessie está vivo

```bash
curl http://localhost:19120/api/v1/trees
```

Deberías ver algo como:

```json
{
  "token": null,
  "references": [
    {
      "type": "BRANCH",
      "name": "main",
      "hash": "2e1cfa82b035c26cbbbdae632cea070514eb8b773f616aaeaf668e2f0be8f10d"
    }
  ],
  "hasMore": false
}
```

### PASO 4 - Crear ramas (dev, staging, prod)

**Creamos un script**

```bash
python src/nessie/01_create_branches.py
```

### PASO 5 - Listar ramas

```bash
curl http://localhost:19120/api/v1/trees
```

**Deberías ver**

- main
- dev
- staging
- prod

### PASO 6 - Integrar Iceberg con Nessie y crear commit en dev

Spark escribe -> Nessie registra el commit -> Iceberg guarda los archivos -> MinIO los almacena.
DuckDB lee -> Nessie le dice qué snapshot usar -> Iceberg le da los archivos.
Ahora vamos a leer la tabla Iceberg del Lab 2, pero usando Nessie como catálogo.

```bash
python src/spark/04_nessie_commit_dev.py
```

### PASO 8 - Ver commits de la rama dev

```bash
curl http://localhost:19120/api/v1/trees/tree/dev/log
```

### PASO 9 - Merge dev -> staging

Creamos script:
`src/nessie/02_merge_dev_to_staging.py`

### PASO 10 - Validar que staging tiene los cambios

```bash
curl http://localhost:19120/api/v1/trees/tree/staging/log
```

## Validación

- Nessie levanta correctamente
- Ramas creadas: main, dev, staging, prod
- Iceberg puede leer usando Nessie como catálogo
- Cambios hechos en dev no afectan staging/prod
- Merge dev -> staging funciona

## Código adicional opcional

- Borrar una rama:

```python
h = requests.get(f"{BASE}/trees/tree/staging").json()["hash"]
requests.delete(f"{BASE}/trees/branch/staging", params={"expectedHash": h})
```

## Resultado esperado

- Al finalizar este lab, deberías tener:
- Un catálogo Nessie funcionando
- Ramas dev/staging/prod
- Integración Iceberg <-> Nessie
- Commits y merges funcionando
- Versionado de datos como código
- Este es el corazón de la gobernanza del Lakehouse.
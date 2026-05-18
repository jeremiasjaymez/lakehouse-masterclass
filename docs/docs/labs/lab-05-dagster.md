# LAB 5 - Dagster: Orquestación Moderna del Lakehouse

Objetivo: crear un pipeline orquestado bronze -> silver -> gold usando Dagster, integrarlo con Spark y preparar el terreno para IA y Data Quality.

## Objetivo del lab

- Instalar y levantar Dagster localmente.
- Crear assets (bronze, silver, gold).
- Integrar Spark dentro de Dagster.
- Ejecutar pipelines manualmente y con schedules.
- Visualizar lineage.

## Prerrequisitos

- LAB 0 (setup global)
- LAB 1 (MinIO)
- LAB 2 (Iceberg)
- LAB 3 (Nessie)
- LAB 4 (Spark)
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

Dagster ya está instalado vía pyproject.toml.

**Vamos a**

- crear un proyecto Dagster
- definir assets
- integrarlo con Spark
- ejecutar pipelines

### PASO 1 - Crear proyecto Dagster

Las dependencias relevantes ya están declaradas en el proyecto:

```toml
dagster==1.13.4
dagster-webserver==1.13.4
```

```bash
# 2. Scaffold (desde la raíz del repo)
dagster project scaffold --name lakehouse_dagster
```

```bash
# 3. Levantar la UI para verificar
cd lakehouse_dagster
dagster dev
```

### PASO 3 - Crear asset bronze_people

Crear estas carpetas:

- `lakehouse_dagster/lakehouse_dagster/assets/bronze`
- `lakehouse_dagster/lakehouse_dagster/assets/silver`
- `lakehouse_dagster/lakehouse_dagster/assets/gold`

Done. The three __init__.py files have been created:

- `assets/bronze/__init__.py`
- `assets/silver/__init__.py`
- `assets/gold/__init__.py`

Crear `lakehouse_dagster/lakehouse_dagster/assets/bronze/bronze_people.py`.

### PASO 4 - Crear asset silver_people (transformación)

Crear `lakehouse_dagster/lakehouse_dagster/assets/silver/silver_people.py`.

### PASO 5 - Crear asset gold_people (enriquecido)

Crear `lakehouse_dagster/lakehouse_dagster/assets/gold/gold_people.py`.

### PASO 6 - Registrar assets en init.py

Editar estos archivos:

- `lakehouse_dagster/lakehouse_dagster/assets/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/definitions.py`

### PASO 7 - Crear job que ejecute todos los assets

- `/home/jeremias/repos/lakehouse-masterclass/lakehouse_dagster/lakehouse_dagster/jobs/etl_job.py`
- `/home/jeremias/repos/lakehouse-masterclass/lakehouse_dagster/lakehouse_dagster/jobs/__init__.py`

### PASO 8 - Crear schedule diario

Cuando quieras correrlo en horario, agregá `schedules/etl_schedule.py` y `schedules/__init__.py`.

### PASO 10 - Levantar Dagster UI

**Desde la raíz del proyecto**

```bash
cd lakehouse_dagster
dagster dev
```

**Abrir**

```text
http://localhost:3000
```

### PASO 11 - Ejecutar pipeline manualmente

En Dagster UI:

- Abrí <http://127.0.0.1:3000/assets>
- Ir a Assets
- Seleccionar todas las tablas
- Click en Materialize
- Dagster ejecutará `bronze_people`, `silver_people` y `gold_people`

### PASO 12 - Ver lineage

En la UI:

- Ir a Assets
- Click en `gold_people`
- Verás el grafo: `bronze_people -> silver_people -> gold_people`

## Validación

- Dagster levanta sin errores
- Podés ver los assets en la UI
- Podés ejecutar el pipeline
- El lineage se muestra correctamente
- Los assets se ejecutan en orden

## Resultado esperado

- Al finalizar este lab, deberías tener:
- Un proyecto Dagster funcionando
- Assets bronze -> silver -> gold
- Un job ETL
- Un schedule diario
- Lineage visual
- Integración lista para Spark e IA
- Este es el motor de orquestación del Lakehouse.
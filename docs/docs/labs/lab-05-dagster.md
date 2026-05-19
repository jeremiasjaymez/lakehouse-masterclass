# LAB 5 - Dagster: Orquestación Moderna del Lakehouse

Objetivo: crear un pipeline orquestado bronze -> silver -> gold usando Dagster, integrarlo con Spark y preparar el terreno para IA y Data Quality.

## ¿Por qué Dagster?

Un Lakehouse sin orquestación son scripts cron sueltos y esperanza. Podríamos usar Airflow, pero **Dagster** apuesta a un modelo más moderno: pensás en **assets** (las tablas y datasets que producís) en vez de tasks. Eso te da lineage automático, observabilidad por dataset y testing más fácil. Es open-source, self-hostable, y la API moderna (`ConfigurableResource`, software-defined assets) hace que orquestar un Lakehouse se sienta natural.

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

#Agregar variable en lakehouse_dagster/.env
export DAGSTER_HOME=/home/jeremias/repos/lakehouse-masterclass/.dagster

```bash
# 3. Levantar la UI para verificar
cd lakehouse_dagster
dagster dev
```

```yaml
[project]
name = "lakehouse_dagster"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11,<3.15"
dependencies = [
    "boto3==1.43.10",
    "dagster==1.13.5",
    "dagster-cloud==1.13.5",
    "ollama==0.6.2",
    "pandas==3.0.3",
    "pyiceberg==0.11.1",
    "pyspark==4.1.1",
]

[project.optional-dependencies]
dev = [
    "dagster-webserver==1.13.5",
    "pytest",
]

[build-system]
requires = ["hatchling>=1.19.0"]
build-backend = "hatchling.build"

[tool.dagster]
module_name = "lakehouse_dagster.definitions"
code_location_name = "lakehouse_dagster"

[dependency-groups]
dev = [
    "dagster-webserver>=1.13.5",
]

```

### PASO 3 - Crear asset bronze_people

Crear estas carpetas con su `__init__.py` vacío:

- `lakehouse_dagster/lakehouse_dagster/assets/bronze/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/assets/silver/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/assets/gold/__init__.py`

!!! note
    El `__init__.py` vacío es necesario para que `load_assets_from_package_module` los detecte como paquetes Python.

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

### PASO 9 - Levantar Dagster UI

**Desde la raíz del proyecto**

```bash
cd lakehouse_dagster
dagster dev
```

**Abrir**

```text
http://localhost:3000
```

### PASO 10 - Ejecutar pipeline manualmente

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
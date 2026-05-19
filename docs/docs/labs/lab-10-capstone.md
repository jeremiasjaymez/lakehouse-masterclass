# LAB 10 - Capstone Project: Lakehouse Completo + IA Integrada

!!! tip
    En este capstone vas a construir un Lakehouse completo, automatizado, versionado, orquestado y enriquecido con IA, ejecutando un pipeline real de punta a punta.

## ¿Por qué un Capstone?

Cada lab por separado te muestra una pieza. El Capstone te obliga a ver el sistema **como un todo**: Terraform levanta la infra, Vault entrega secretos, Spark lee de MinIO via Nessie, Dagster orquesta, IA enriquece, CI/CD valida. Ese "click mental" de ver el flujo end-to-end es lo que diferencia a alguien que "tocó cada herramienta" de alguien que puede construir y razonar sobre el sistema completo.

## Objetivo del lab

- Levantar toda la infraestructura con Terraform.
- Cargar datos en MinIO (bronze).
- Crear tablas Iceberg versionadas con Nessie.
- Ejecutar ETLs Spark -> Iceberg.
- Orquestar todo con Dagster.
- Enriquecer datos con embeddings.
- Habilitar consultas en lenguaje natural con LLM local.
- Validar CI/CD.
- Ejecutar el pipeline completo end-to-end.

## Prerrequisitos

- LAB 0 a LAB 9 completados.
- Repositorio GitHub funcionando.
- Ollama instalado.
- Terraform instalado.
- Entorno activado:

```bash
source .venv/bin/activate
```

## Arquitectura final del capstone

```text
               +-------------------+
               |     Terraform     |
               |  (Infra as Code)  |
               +---------+---------+
                         |
                         v
+---------+     +---------+---------+     +---------+
|  Vault  |     |      MinIO        |     |  Nessie |
|Secrets  |<--->|   (S3 Storage)    |<--->| Catalog |
+---------+     +---------+---------+     +---------+
                         |
                         v
                   +-----+------+
                   |   Iceberg  |
                   |  Tables    |
                   +-----+------+
                         |
                         v
                   +-----+------+
                   |   Spark    |
                   |  Compute   |
                   +-----+------+
                         |
                         v
                   +-----+------+
                   |  Dagster   |
                   | Orchestration |
                   +-----+------+
                         |
                         v
                   +-----+------+
                   |    IA      |
                   |Embeddings +|
                   |LLM (Ollama)|
                   +------------+
```

### PASO 1 - Levantar toda la infraestructura con Terraform

**Desde infra/terraform**

```bash
terraform init
terraform apply -auto-approve
```

**Esto levanta**

- MinIO
- Nessie
- Vault
- Spark

**Validar**

```bash
docker ps
```

### PASO 2 - Cargar datos en bronze (MinIO)

**Archivo**

```text
data/bronze/people.csv
```

**Contenido**

```csv
id,name,bio
1,Jeremias,"Data engineer apasionado por IA"
2,Mirian,"Especialista en UX y diseño"
3,Ada,"Perra salchicha muy inteligente"
```

**Subir a MinIO**

```bash
python src/minio/upload.py
```

### PASO 3 - Crear tabla Iceberg versionada con Nessie

**En Spark**

```python
spark.sql("""
CREATE TABLE nessie.db.people (
    id INT,
    name STRING,
    bio STRING
)
USING iceberg
""")
```

**Insertar datos**

```python
df = spark.read.csv("s3a://bronze/people.csv", header=True)
df.write.format("iceberg").mode("overwrite").save("nessie.db.people")
```

### PASO 4 - Crear rama dev en Nessie

```bash
curl -X POST "http://localhost:19120/api/v1/trees/branch/dev?sourceRef=main"
```

### PASO 5 - Ejecutar ETL Spark (bronze -> silver)

**src/spark/etl_bronze_to_silver.py**

```python
silver_df = bronze_df.withColumn("name_upper", F.upper("name"))
silver_df.write.format("iceberg").mode("overwrite").save("nessie.db.people_silver")
```

**Ejecutar**

```bash
python src/spark/etl_bronze_to_silver.py
```

### PASO 6 - Enriquecer datos con IA (embeddings)

`src/ai/enrich_embeddings.py`:

```python
df["embedding"] = df["bio"].apply(lambda x: model.encode(x).tolist())
```

**Guardar en Iceberg**

```python
spark_df.write.format("iceberg").mode("overwrite").save("nessie.db.people_embeddings")
```

### PASO 7 - Crear asset Dagster para pipeline completo

**lakehouse_dagster/lakehouse_dagster/assets/pipeline.py**

```python
@asset
def bronze_people():
    return pd.read_csv("data/bronze/people.csv")

@asset
def silver_people(bronze_people):
    bronze_people["name_upper"] = bronze_people["name"].str.upper()
    return bronze_people

@asset
def enriched_people(silver_people):
    silver_people["embedding"] = silver_people["bio"].apply(lambda x: model.encode(x).tolist())
    return silver_people
```

### PASO 8 - Crear job Dagster

```python
etl_job = define_asset_job("lakehouse_etl")
```

### PASO 9 - Ejecutar pipeline completo en Dagster

**En la UI**

- Abrí <http://localhost:3000>.
- Seleccioná `enriched_people`.
- Hacé click en Materialize.
- Dagster ejecuta `bronze_people -> silver_people -> enriched_people`.

### PASO 10 - Consultas en lenguaje natural (LLM local)

**Ejecutar**

```bash
python src/ai/run_generated_sql.py
```

**Ejemplo de prompt**

```text
mostrame las bios en mayúsculas ordenadas por id
```

- El LLM genera SQL
- Spark ejecuta SQL
- Devuelve resultados

## Checkpoint de validación

!!! important
    Completá esta validación antes de cerrar el capstone.

- Infra levantada con Terraform
- Datos cargados en MinIO
- Tablas Iceberg creadas
- Versionado con Nessie funcionando
- ETL Spark funcionando
- Embeddings generados
- Dagster orquestando todo
- LLM generando SQL
- Pipeline end-to-end funcionando

## Entrega final del capstone

!!! note
    Esta es la entrega sugerida para cerrar la masterclass con evidencia técnica y de comunicación.

1. Repositorio GitHub con `infra/terraform`, `src/spark`, `src/ai`, `lakehouse_dagster`, `data/bronze` y `.github/workflows`.
2. Documento PDF con arquitectura, explicación del pipeline, capturas de Dagster y ejemplos de SQL generados por IA.
3. Video opcional con la ejecución end-to-end del pipeline.

## Resultado esperado

!!! note
    Esta sección resume el estado mínimo esperado al cerrar el lab.

Al finalizar este lab, habrás construido un Lakehouse moderno, completo, automatizado, versionado, seguro y con IA integrada, comparable al stack real de empresas como:

- Netflix
- Uber
- Shopify
- Airbnb
- Este es el cierre perfecto de la masterclass.

!!! tip
    Próximos entregables posibles: README final del repositorio, portada del PDF, sílabus académico, landing page comercial y script de demo final para presentar el capstone.
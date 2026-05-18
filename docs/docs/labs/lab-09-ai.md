# LAB 9 - IA Aplicada al Lakehouse

!!! tip
    En este lab vas a integrar IA al Lakehouse usando modelos open-source locales, generar embeddings, enriquecer datos y habilitar consultas en lenguaje natural.

## Objetivo del lab

- Instalar y usar Ollama para correr LLMs localmente.
- Generar embeddings con SentenceTransformers.
- Guardar embeddings en Iceberg como columnas vectoriales.
- Crear un ETL con IA (bronze -> silver enriched).
- Crear un SQL Generator usando un LLM local.
- Integrar IA con Spark y Dagster.

## Prerrequisitos

- LAB 0 a LAB 8 completados.
- Spark funcionando.
- MinIO funcionando.
- Iceberg funcionando.
- Dagster funcionando.
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

Este lab requiere instalar Ollama en WSL2.

### PASO 1 - Instalar Ollama en WSL2

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Validar**

```bash
ollama --version
```

### PASO 2 - Descargar modelos necesarios

**Modelo para SQL generation (LLM)**

```bash
ollama pull llama3.1
```

**Modelo para embeddings**

```bash
ollama pull nomic-embed-text
```

Pero en este lab usaremos SentenceTransformers para embeddings (más rápido y liviano).

### PASO 3 - Crear carpeta IA

```bash
mkdir -p src/ai
```

### PASO 4 - Generar embeddings con SentenceTransformers

**Crear archivo** `src/ai/generate_embeddings.py`

```python
from sentence_transformers import SentenceTransformer
import pandas as pd

model = SentenceTransformer("all-MiniLM-L6-v2")
df = pd.read_csv("data/bronze/people.csv")
df["embedding"] = df["name"].apply(lambda x: model.encode(x).tolist())
df.to_json("data/silver/people_with_embeddings.json", orient="records")
print(df.head())
```

**Ejecutar**

```bash
python src/ai/generate_embeddings.py
```

- Esto genera embeddings de 384 dimensiones.

### PASO 5 - Guardar embeddings en Iceberg

Creá el script `src/ai/save_embeddings_iceberg.py`.

```python
from spark_iceberg_session import get_spark
import pandas as pd

spark = get_spark()
df = pd.read_json("data/silver/people_with_embeddings.json")
spark_df = spark.createDataFrame(df)

(
    spark_df.write
    .format("iceberg")
    .mode("overwrite")
    .save("lakehouse.silver_people_embeddings")
)

spark.stop()
```

**Ejecutar**

```bash
python src/ai/save_embeddings_iceberg.py
```

### PASO 6 - Validar embeddings en Iceberg

```bash
python - << 'EOF'
from spark_iceberg_session import get_spark
spark = get_spark()
df = spark.read.format("iceberg").load("lakehouse.silver_people_embeddings")
df.show(truncate=False)
spark.stop()
EOF
```

- Deberías ver una columna embedding con arrays de floats.

### PASO 7 - Crear un SQL Generator usando Ollama

**Crear archivo** `src/ai/sql_generator.py`

```python
import requests

def generate_sql(prompt):
    payload = {
        "model": "llama3.1",
        "prompt": f"Convert this request into SQL for Spark: {prompt}"
    }
    resp = requests.post("http://localhost:11434/api/generate", json=payload)
    return resp.json()["response"]

if __name__ == "__main__":
    q = "mostrame los nombres en mayúsculas"
    print(generate_sql(q))
```

**Ejecutar**

```bash
python src/ai/sql_generator.py
```

- Deberías ver SQL generado automáticamente.

### PASO 8 - Ejecutar SQL generado en Spark

**Crear archivo** `src/ai/run_generated_sql.py`

```python
from spark_iceberg_session import get_spark
from sql_generator import generate_sql

spark = get_spark()
prompt = "mostrame los nombres en mayúsculas"
sql = generate_sql(prompt)

print("SQL generado:", sql)

df = spark.sql(sql)
df.show()

spark.stop()
```

**Ejecutar**

```bash
python src/ai/run_generated_sql.py
```

- Esto convierte lenguaje natural -> SQL -> resultado real.

### PASO 9 - Integrar IA en Dagster (ETL enriquecido)

Creá el asset `lakehouse_dagster/lakehouse_dagster/assets/ai_enriched_people.py`.

```python
from dagster import asset
from sentence_transformers import SentenceTransformer
import pandas as pd

model = SentenceTransformer("all-MiniLM-L6-v2")

@asset
def silver_people_embeddings(bronze_people):
    df = bronze_people.copy()
    df["embedding"] = df["name"].apply(lambda x: model.encode(x).tolist())
    return df
```

Registrar en `__init__.py`.

### PASO 10 - Ejecutar pipeline con IA

En la UI de Dagster:

- Ir a Assets.
- Seleccionar `silver_people_embeddings`.
- Hacer click en Materialize.
- Dagster ejecuta IA dentro del pipeline.

## Checkpoint de validación

!!! important
    Completá esta validación antes de continuar con el siguiente bloque.

- Ollama instalado y funcionando
- Embeddings generados correctamente
- Embeddings guardados en Iceberg
- SQL generado por LLM local
- SQL ejecutado en Spark
- Dagster ejecuta IA dentro del pipeline

## Código adicional opcional

- Búsqueda semántica (vector similarity):

```sql
spark.sql("""
SELECT *, vector_distance(embedding, ARRAY(...)) AS score
FROM lakehouse.silver_people_embeddings
ORDER BY score ASC
""")
```

## Resultado esperado

!!! note
    Esta sección resume el estado mínimo esperado al cerrar el lab.

Al finalizar este lab, deberías tener:

- IA integrada al Lakehouse
- Embeddings almacenados en Iceberg
- SQL Generator con LLM local
- Pipelines Dagster con IA
- Spark ejecutando consultas generadas por IA
- Este lab convierte tu Lakehouse en un sistema inteligente y moderno, comparable al stack de empresas como Netflix, Uber o Shopify.
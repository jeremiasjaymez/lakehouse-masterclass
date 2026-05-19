# LAB 4 - Spark: Compute Layer sobre Iceberg + MinIO

!!! tip
    En este lab vas a usar Spark como motor de cómputo del Lakehouse, leyendo y escribiendo tablas Iceberg sobre MinIO. Si querés, también podés usar Nessie como catálogo.

## ¿Por qué Spark?

Necesitamos un motor de cómputo que entienda Iceberg, escale de un laptop a un cluster y sea estándar de la industria. **Apache Spark** sigue siendo la opción más madura para batch sobre Lakehouse: tiene el conector Iceberg más completo (incluyendo `MERGE INTO`, branching, time-travel SQL) y se integra con Nessie de forma nativa. Lo corremos en modo `local[*]` — exactamente la misma API que usarías en EMR, Dataproc o un cluster k8s on-prem.

## Objetivo del lab

- Levantar Spark en modo local.
- Leer datos desde Iceberg.
- Construir un ETL simple: bronze -> silver.
- Escribir resultados nuevamente en Iceberg.

## Prerrequisitos

- LAB 0, 1, 2 y 3 completados.
- MinIO corriendo (http://localhost:9000).
- Opcional, pero recomendado: Nessie corriendo (http://localhost:19120).
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup específico

Ya tenés pyspark instalado vía pyproject.toml.

En este lab vas a:

- Levantar Spark en modo local.
- Conectarlo a Iceberg.
- Ejecutar un ETL end-to-end.

### PASO 1 - Crear carpeta para scripts Spark

```bash
mkdir -p src/spark
```

### PASO 2 - Crear un SparkSession básico (modo local)

Archivo de referencia: `src/spark/05_spark_session.py`.

**Ejecutar**

```bash
python src/spark/05_spark_session.py
```

- Si ves los números del 0 al 9, Spark está OK.

### PASO 3 - Configurar Spark para hablar con Iceberg + MinIO

**Suposiciones de esta configuración**

- `Warehouse: s3://bronze/iceberg`
- `Endpoint MinIO: http://localhost:9000`
- Archivo de referencia: `src/spark/utils.py`

### PASO 4 - Leer una tabla Iceberg desde Spark

Suponiendo que en el Lab 2 creaste una tabla `iceberg.bronze_people` en `s3://bronze/iceberg/people`, ahora la vamos a leer vía catálogo `lakehouse`.

Archivo de referencia: `src/spark/06_read_iceberg_people.py`.

!!! note
    Si ves tus filas (`Jeremias`, `Mirian`, etc.), Spark ya está leyendo Iceberg correctamente.

### PASO 5 - Crear y validar ETL bronze -> silver

**Vamos a hacer lo siguiente**

- Leer `bronze_people`.
- Limpiar y transformar los datos.
- Escribir `silver_people`.
- Usar `src/spark/07_etl_bronze_to_silver.py`.
- Ejecutar `python src/spark/07_etl_bronze_to_silver.py`.

!!! tip
    Opción B: desde DuckDB, si tenés el mismo warehouse configurado.

```sql
SELECT * FROM iceberg_scan('s3://bronze/iceberg/warehouse/silver_people');
```

### PASO 7 - (Opcional) Integrar Nessie como catálogo

Si querés usar Nessie en lugar del catálogo Hadoop, tomá como referencia `src/spark/spark_iceberg_nessie_session.py` y el método `get_spark_with_nessie`.

## Checkpoint de validación

!!! important
    Completá esta validación antes de continuar con el siguiente bloque.

- Spark corre en modo local.
- Podés leer una tabla Iceberg desde Spark.
- El ETL bronze -> silver se ejecuta sin errores.
- La tabla silver_people existe y tiene columnas nuevas (name_upper, ingestion_ts).
- Opcional: podés leer tablas vía catálogo Nessie.

## Resultado esperado

!!! note
    Esta sección resume el estado mínimo esperado al cerrar el lab.

Al finalizar este lab, deberías tener:

- Spark integrado al Lakehouse.
- Lectura/escritura sobre Iceberg.
- Un ETL funcional bronze -> silver.
- Base perfecta para orquestar con Dagster en el siguiente lab.
# src/spark/09_spark_with_vault.py
"""
PASO 9 — Spark + Vault
Demuestra cómo inyectar credenciales de MinIO en Spark leyéndolas de Vault
en lugar de hardcodearlas (compará con src/spark/utils.py).
"""
import sys
from pathlib import Path
from pyspark.sql import SparkSession

# Permitir importar src/vault/read_secrets.py sin instalarlo como paquete
sys.path.append(str(Path(__file__).resolve().parents[1]))
from vault.read_secrets import read_secret


def mask(value: str, visible: int = 3) -> str:
    return value[:visible] + "***" if value else "<empty>"


# 1) Traer credenciales desde Vault
print("== Paso 1: leyendo secreto 'minio' desde Vault ==")
creds = read_secret("minio")
print(f"  access_key = {mask(creds['access_key'])}")
print(f"  secret_key = {mask(creds['secret_key'])}")
print("  (las credenciales NO están en el código fuente)\n")

# 2) Construir Spark inyectando los secretos
print("== Paso 2: creando SparkSession con creds de Vault ==")
spark = (
    SparkSession.builder
    .appName("spark-with-vault")
    .master("local[*]")
    .config(
        "spark.jars.packages",
        "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.7.1,"
        "org.apache.hadoop:hadoop-aws:3.3.4",
    )
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    )
    .config("spark.sql.catalog.iceberg", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.iceberg.type", "hadoop")
    .config("spark.sql.catalog.iceberg.warehouse", "s3a://bronze/iceberg/warehouse")
    .config("spark.hadoop.fs.s3a.endpoint", "http://localhost:9000")
    # 👇 ACÁ está la magia: vienen de Vault, no de un literal
    .config("spark.hadoop.fs.s3a.access.key", creds["access_key"])
    .config("spark.hadoop.fs.s3a.secret.key", creds["secret_key"])
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

# 3) Probar que las credenciales son válidas leyendo una tabla real
print("\n== Paso 3: leyendo iceberg.bronze_people para probar el acceso ==")
df = spark.read.format("iceberg").load("iceberg.bronze_people")
df.show()
print(f"OK ✅ — {df.count()} filas leídas usando credenciales de Vault")

spark.stop()
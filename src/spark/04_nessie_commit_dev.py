"""
PASO 7 — Crear un commit en la rama dev de Nessie
==================================================
Simula:
    UPDATE nessie.bronze.people SET name = 'Jeremias DEV' WHERE id = 1;

El UPDATE genera un nuevo snapshot en Iceberg → Nessie lo registra
como un commit en la rama dev, sin tocar main.
"""

from pyspark.sql import SparkSession

# ── Iceberg 1.7.1 trae internamente Nessie 0.79.0 como cliente.
# ── nessie-spark-extensions debe coincidir con esa versión.
PACKAGES = (
    "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.7.1,"
    "org.apache.hadoop:hadoop-aws:3.3.4,"
    "org.projectnessie.nessie-integrations:nessie-spark-extensions-3.5_2.12:0.79.0"
)

spark = (
    SparkSession.builder.appName("NessieCommit-Dev")
    .config("spark.jars.packages", PACKAGES)
    # Extensiones: Iceberg SQL + Nessie SQL (USE REFERENCE, SHOW REFERENCE, etc.)
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions,"
        "org.projectnessie.spark.extensions.NessieSparkSessionExtensions",
    )
    # Nessie catalog — apunta al servidor local
    .config("spark.sql.catalog.nessie", "org.apache.iceberg.spark.SparkCatalog")
    .config(
        "spark.sql.catalog.nessie.catalog-impl",
        "org.apache.iceberg.nessie.NessieCatalog",
    )
    .config("spark.sql.catalog.nessie.uri", "http://localhost:19120/api/v1")
    .config("spark.sql.catalog.nessie.ref", "main")  # rama por defecto
    .config("spark.sql.catalog.nessie.authentication.type", "NONE")
    .config(
        "spark.sql.catalog.nessie.warehouse", "s3a://bronze/iceberg/nessie-warehouse"
    )
    # MinIO (S3 compatible)
    .config("spark.hadoop.fs.s3a.endpoint", "http://localhost:9000")
    .config("spark.hadoop.fs.s3a.access.key", "admin")
    .config("spark.hadoop.fs.s3a.secret.key", "password")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# ─────────────────────────────────────────────────────────────────────────────
# 1. PREPARAR TABLA EN MAIN
#    Creamos namespace + tabla con datos de ejemplo (si no existen todavía).
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 55)
print("  Usando rama: MAIN")
print("=" * 55)
spark.sql("SHOW REFERENCE IN nessie").show()

spark.sql("CREATE NAMESPACE IF NOT EXISTS nessie.bronze")

spark.sql("""
    CREATE TABLE IF NOT EXISTS nessie.bronze.people (
        id   INT,
        name STRING
    )
    USING iceberg
""")

# Seed solo si está vacía
count = spark.sql("SELECT COUNT(*) AS n FROM nessie.bronze.people").collect()[0]["n"]
if count == 0:
    spark.sql("""
        INSERT INTO nessie.bronze.people VALUES
            (1, 'Alice'),
            (2, 'Bob'),
            (3, 'Carol'),
            (4, 'Diana')
    """)
    print("Datos iniciales insertados en main.")

print("\n[MAIN] Estado actual:")
spark.sql("SELECT * FROM nessie.bronze.people ORDER BY id").show()

# ─────────────────────────────────────────────────────────────────────────────
# 2. CAMBIAR A LA RAMA DEV
#    Recreamos dev desde el estado actual de main para asegurarnos de que
#    incluye la tabla (la rama puede haber sido creada antes de la tabla).
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 55)
print("  Cambiando a rama: DEV")
print("=" * 55)
spark.sql("DROP BRANCH IF EXISTS dev IN nessie")
spark.sql("CREATE BRANCH dev IN nessie FROM main")
spark.sql("USE REFERENCE dev IN nessie")
spark.sql("SHOW REFERENCE IN nessie").show()

print("[DEV] Estado antes del commit:")
spark.sql("SELECT * FROM nessie.bronze.people ORDER BY id").show()

# ─────────────────────────────────────────────────────────────────────────────
# 3. EL COMMIT — UPDATE en la rama dev
#    Esto crea un nuevo snapshot en Iceberg → commit en Nessie dev.
#    La rama main NO se ve afectada.
# ─────────────────────────────────────────────────────────────────────────────
print("Aplicando UPDATE en dev...")
spark.sql("""
    UPDATE nessie.bronze.people
    SET    name = 'Jeremias DEV'
    WHERE  id   = 1
""")
print("  ✓ UPDATE aplicado → nuevo snapshot generado en dev\n")

print("[DEV] Estado DESPUÉS del commit:")
spark.sql("SELECT * FROM nessie.bronze.people ORDER BY id").show()

# ─────────────────────────────────────────────────────────────────────────────
# 4. VERIFICAR QUE MAIN NO CAMBIÓ
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 55)
print("  Volviendo a rama: MAIN  (debe estar sin cambios)")
print("=" * 55)
spark.sql("USE REFERENCE main IN nessie")
spark.sql("SHOW REFERENCE IN nessie").show()

print("[MAIN] Estado (sin cambios esperados):")
spark.sql("SELECT * FROM nessie.bronze.people ORDER BY id").show()

# ─────────────────────────────────────────────────────────────────────────────
# 5. MOSTRAR EL COMMIT EN NESSIE VÍA REST API
# ─────────────────────────────────────────────────────────────────────────────
import requests  # noqa: E402

BASE = "http://localhost:19120/api/v1"
print("=" * 55)
print("  Commits en la rama DEV (Nessie REST API)")
print("=" * 55)
log = requests.get(f"{BASE}/trees/tree/dev/log").json()
for entry in log.get("logEntries", [])[:5]:  # últimos 5 commits
    meta = entry.get("commitMeta", {})
    print(f"  hash   : {entry.get('hash', '')[:12]}...")
    print(f"  mensaje: {meta.get('message', '')}")
    print(f"  autor  : {meta.get('author', '')}")
    print(f"  fecha  : {meta.get('commitTime', '')}")
    print()

spark.stop()

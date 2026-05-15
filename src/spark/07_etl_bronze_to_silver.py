from utils import get_spark
from pyspark.sql import functions as F

spark = get_spark("etl-bronze-to-silver")

# Leer tabla bronze
bronze_df = spark.read.format("iceberg").load("iceberg.bronze_people")

print("=== Bronze (original) ===")
bronze_df.show()

# Transformaciones
silver_df = (
    bronze_df
    .withColumn("name_upper", F.upper(F.col("name")))
    .withColumn("ingestion_ts", F.current_timestamp())
)

print("=== Silver (transformado) ===")
silver_df.show()

# Escribir como tabla Iceberg silver
silver_df.writeTo("iceberg.silver_people").createOrReplace()

print("Tabla silver_people creada con", silver_df.count(), "filas")

spark.stop()

from utils import get_spark_with_nessie

# rama main (default)
# spark = get_spark_with_nessie()

# o en rama dev
spark = get_spark_with_nessie(ref="dev")

df = spark.read.format("iceberg").load("nessie.bronze.people")
df.show()

from utils import get_spark

spark = get_spark("mi-app")
spark.sql("SELECT * FROM iceberg.bronze_people").show()
# df = spark.read.format("iceberg").load("iceberg.bronze_people").show()

spark.stop()

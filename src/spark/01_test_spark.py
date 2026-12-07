# Pre-work: chequea que Spark + Java andan Y deja bajados los jars del curso.
#
# Pedimos los paquetes de Iceberg, hadoop-aws y el bundle de AWS acá, aunque no los
# usemos, para que Spark los descargue a ~/.ivy2/ hoy y no en el medio de la clase
# (son ~300 MB). No necesita el storage ni Nessie corriendo.
from pyspark.sql import SparkSession
from utils import PACKAGES, PACKAGES_NESSIE

todos_los_jars = ",".join(sorted(set(f"{PACKAGES},{PACKAGES_NESSIE}".split(","))))

spark = (
    SparkSession.builder.appName("test")
    .master("local[*]")
    .config("spark.jars.packages", todos_los_jars)
    .getOrCreate()
)
print("master =", spark.sparkContext.master)  # todo el "cluster" es este proceso
df = spark.range(5)
df.show()  # tenés que ver los números del 0 al 4
print("Spark OK — jars del curso cacheados en ~/.ivy2/")
spark.stop()

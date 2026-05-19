from utils import get_spark
import pandas as pd

spark = get_spark("save-embeddings")

df = pd.read_json("data/silver/people_with_embeddings.json")
spark_df = spark.createDataFrame(df)

spark_df.writeTo("iceberg.silver_people_embeddings").createOrReplace()

print("Tabla silver_people_embeddings guardada con", spark_df.count(), "filas")

spark.stop()

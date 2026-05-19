import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))       # src/spark  → utils
sys.path.insert(0, str(Path(__file__).parent.parent / "ai"))  # src/ai → sql_generator

from utils import get_spark
from sql_generator import generate_sql

spark = get_spark()
spark.sql("USE iceberg")  # el LLM a veces omite el catalog, esto lo resuelve
prompt = "mostrame los nombres en mayúsculas."
sql = generate_sql(prompt)

print("SQL generado:", sql)

df = spark.sql(sql)
df.show()

spark.stop()
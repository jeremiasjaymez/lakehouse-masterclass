from lakehouse_dagster.assets.bronze import bronze_people
from lakehouse_dagster.assets.silver import silver_people
from lakehouse_dagster.assets.gold import gold_people

# Importamos los assets del demo de Vault.
from lakehouse_dagster.assets.vault_demo import minio_check

__all__ = [
    "bronze_people",
    "silver_people",
    "gold_people",
    "minio_check",
]

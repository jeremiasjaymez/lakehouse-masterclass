"""
PASO 12 — De la memoria de Dagster al Lakehouse.

gold_people vive en memoria: cuando termina el run, desaparece. Este asset lo
escribe como tabla Iceberg en el catálogo Nessie (nessie.gold.people), así que
cualquier motor que hable Iceberg REST (Spark, DuckDB, Trino...) lo encuentra
por nombre.

No usa Spark: pyiceberg escribe Parquet + metadata directo desde Python. Para
15 filas, levantar una JVM sería matar una mosca con un cañón.
"""

import pyarrow as pa
from dagster import AssetExecutionContext, MaterializeResult, asset
from pyiceberg.catalog import load_catalog

NESSIE_URI = "http://localhost:19120/iceberg"
TABLE = "gold.people"


def _catalog(branch: str = "main"):
    # Con el protocolo REST, la rama de Nessie va al final de la URI.
    # El endpoint del storage lo informa Nessie; las credenciales las pone el
    # cliente. Están hardcodeadas como en src/spark/utils.py: el Lab 6 las saca
    # del código con Vault.
    return load_catalog(
        "nessie",
        type="rest",
        uri=f"{NESSIE_URI}/{branch}",
        **{
            "s3.access-key-id": "admin",
            "s3.secret-access-key": "password",
        },
    )


@asset(group_name="gold")
def gold_people_iceberg(
    context: AssetExecutionContext, gold_people
) -> MaterializeResult:
    catalog = _catalog()
    # Igual que con Spark: en un catálogo REST los namespaces no se crean solos.
    catalog.create_namespace_if_not_exists("gold")

    tabla_arrow = pa.Table.from_pandas(gold_people, preserve_index=False)
    if catalog.table_exists(TABLE):
        tabla = catalog.load_table(TABLE)
    else:
        tabla = catalog.create_table(TABLE, schema=tabla_arrow.schema)

    # overwrite reemplaza el contenido. Cada materialización es un commit nuevo
    # en Nessie: el historial vive ahí (Nessie guarda solo el snapshot actual de
    # cada commit; para viajar en el tiempo se usan sus commits y ramas).
    tabla.overwrite(tabla_arrow)
    snapshot = tabla.refresh().current_snapshot()
    context.log.info(f"nessie.{TABLE} escrita: {len(tabla_arrow)} filas")
    return MaterializeResult(
        metadata={
            "tabla": f"nessie.{TABLE}",
            "filas": len(tabla_arrow),
            "snapshot_id": str(snapshot.snapshot_id),
        }
    )

from dagster import Definitions, load_assets_from_package_module

from lakehouse_dagster.assets import bronze, silver, gold
# Importamos los jobs, que recién definimos en el paso anterior
from lakehouse_dagster.jobs import etl_job, bronze_job, silver_job, gold_job
# Importamos el schedule, que recién definimos en el paso anterior
from lakehouse_dagster.schedules import daily_etl_schedule

defs = Definitions(
    assets=[
        *load_assets_from_package_module(bronze, group_name="bronze"),
        *load_assets_from_package_module(silver, group_name="silver"),
        *load_assets_from_package_module(gold,   group_name="gold"),
    ],
    #Agregado luego, en el paso de definición de jobs
    jobs=[etl_job, bronze_job, silver_job, gold_job],
    #Agregado luego, en el paso de definición de schedules
    schedules=[daily_etl_schedule],
    # resources={"spark": ..., "nessie": ...},
)
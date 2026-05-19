# LAB 2 - Iceberg: Tablas ACID sobre MinIO

Objetivo: crear tablas Iceberg sobre MinIO, entender snapshots, time travel y dejar listo el table format del Lakehouse.

## ¿Por qué Iceberg?

Tirar Parquets sueltos en un bucket no es un Lakehouse, es un pantano. Te faltan: transacciones ACID, schema evolution sin reescribir todo, time-travel y un manifiesto que evite escanear millones de archivos. **Apache Iceberg** te da todo eso como un table format abierto, neutral (gobernanza Apache), soportado por Spark, Flink, Trino, DuckDB, Snowflake y BigQuery. La gracia: tus datos siguen siendo Parquet en MinIO — Iceberg es solo metadata. Si mañana cambiás de motor de compute, las tablas siguen intactas.

## Objetivo del lab

- Configurar un catálogo Iceberg.
- Crear una tabla Iceberg sobre MinIO.
- Insertar datos y hacer time travel.

## Prerrequisitos

- LAB 0 y LAB 1 completados.
- MinIO corriendo en http://localhost:9000.
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup específico

Ya instalaste pyiceberg en el pyproject.toml.
Ahora solo vamos a:
- definir el catálogo
- crear tablas
- probar lecturas/escrituras

### PASO 1 - Crear carpeta para scripts de Iceberg

```bash
mkdir -p src/iceberg
```

### PASO 2 - Configurar catálogo Iceberg (simple, sin Nessie aún)

Creamos un catálogo tipo "rest" usando MinIO como warehouse.
`src/iceberg/catalog_config.py`:

> Pero como todavía no montamos un REST catalog, vamos a usar un enfoque más directo con pyiceberg + rutas S3.

Para este lab, vamos a trabajar con Iceberg + DuckDB, que tiene soporte nativo.

### PASO 3 - Preparar datos de ejemplo en MinIO

Asegurarse que exista `data/bronze/people.csv` en MinIO.

### PASO 4 - Abrir DuckDB con soporte Iceberg

```bash
sudo snap install duckdb
duckdb
```

### PASO 5 - Definir el warehouse de Iceberg sobre MinIO

En este lab vamos a usar el filesystem local como warehouse, pero conceptualmente es el mismo patrón que luego usarás con MinIO.

**En DuckDB**

```sql
INSTALL httpfs;
LOAD httpfs;
INSTALL iceberg;
LOAD iceberg;
```

```sql
SET s3_endpoint='localhost:9000';
SET s3_access_key_id='admin';
SET s3_secret_access_key='password';
SET s3_use_ssl=false;
SET s3_url_style='path';
SET s3_region='us-east-1';
```

```sql
SELECT * FROM glob('s3://bronze/*');
```

### PASO 6 - Crear una tabla Iceberg con Spark + datos iniciales

Ejecutar el script `src/spark/02_create_people_table.py`.

**Con DuckDB + configuración inicial, correr**

```sql
SELECT * FROM iceberg_scan('s3://bronze/iceberg/warehouse/bronze_people');
```

**También se puede ejecutar el script**

```bash
python src/duckdb/01_read_people_table.py
```

Para hacer una query como es SQL, hay que tener un catalog Polaris o Nessie.
Por ahora Nessie, Polaris cuando esté más maduro.

### PASO 7 - Insertar nuevos datos en la tabla Iceberg

Ejecutar

```bash
python src/spark/03_insert_people_table.py
```

```sql
SELECT * FROM iceberg_scan('s3://bronze/iceberg/warehouse/bronze_people');
```

También se puede leer con `python src/duckdb/01_read_people_table.py`.

> One limitation to be aware of: DuckDB's Iceberg extension currently has no write support, so INSERT INTO iceberg.bronze_people won't work - writes must go through Spark. DuckDB's role in this lakehouse is as a fast analytical read layer.

### PASO 8 - Ver snapshots (versionado)

Ejecutar

```bash
python src/duckdb/02_read_snapshot_version.py
```

Deberías ver 2 `snapshot_id`.

### PASO 9 - Time travel a snapshot anterior

**Tomá el `snapshot_id` del primer snapshot y ejecutá**

```bash
python src/duckdb/03_read_people_table_as_version.py
```

Deberías ver los datos antes del update.

## Validación

- Podés hacer SELECT * sin errores.
- Hay múltiples snapshots en `iceberg_internals.snapshots`.
- El time travel devuelve el estado anterior de los datos.

## Resultado esperado

- Al finalizar este lab, deberías tener:
- Una tabla Iceberg creada sobre MinIO.
- Datos insertados y modificados.
- Múltiples snapshots registrados.
- Time travel funcionando.
- Este lab deja listo el table format ACID sobre el cual luego vas a:
- conectar Spark
- versionar con Nessie
- orquestar con Dagster
- enriquecer con IA
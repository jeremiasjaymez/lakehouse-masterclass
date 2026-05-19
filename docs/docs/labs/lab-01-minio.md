# LAB 1 - Storage Layer con MinIO

Objetivo: levantar MinIO localmente, crear buckets, conectarse desde Python y dejar listo el storage del Lakehouse.

## ¿Por qué MinIO?

En un Lakehouse, el **storage** es el cimiento: ahí viven los archivos Parquet, los manifiestos de Iceberg y todo lo demás. La API estándar de la industria es S3, pero no queremos depender de AWS para algo tan básico. **MinIO** es un servidor S3-compatible open-source que corre en cualquier lado (tu laptop, un VPS, on-prem) y habla exactamente el mismo protocolo que S3. Lo que aprendás acá se puede extrapolar a otro servicio.

## Objetivo del lab

- Instalar y ejecutar MinIO localmente usando Docker.
- Crear buckets bronze/silver/gold.
- Conectarse desde Python usando boto3.
- Validar que el storage funciona correctamente.

## Prerrequisitos

- LAB 0 completado (WSL2 + Docker + uv + proyecto base).
- Docker Desktop funcionando.
- Entorno virtual activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

Este lab crea el storage layer del Lakehouse.

### PASO 1 - Crear archivo docker-compose para MinIO

**En la raíz del proyecto**

```text
docker-compose.minio.yml
```

### PASO 2 - Levantar MinIO

```bash
docker compose -f docker-compose.minio.yml up -d
```

**Ver logs**

```bash
docker logs -f minio
```

**Esperar hasta ver**

```text
API: http://0.0.0.0:9000
Console: http://0.0.0.0:9001
```

### PASO 3 - Abrir MinIO Console

**Ir a**

<http://localhost:9001>

**Login**

- User: `admin`
- Password: `password`

### PASO 4 - Crear buckets del Lakehouse

**En la consola**

- Click en Buckets
- Crear:
- bronze
- silver
- gold
- Estos serán tus data zones.

### PASO 5 - Crear carpeta de datos local

```bash
mkdir -p data/bronze
mkdir -p data/silver
mkdir -p data/gold
```

### PASO 6 - Crear archivo de prueba

```bash
echo "id,name
1,Jeremias
2,Mirian" > data/bronze/people.csv
```

### PASO 7 - Subir archivo a MinIO (opcional)

Desde la consola web -> bucket bronze -> Upload -> people.csv.

### PASO 8 - Conectarse a MinIO desde Python

Crear el archivo `src/minio/test_minio.py`.

**Ejecutar en root**

```bash
python src/minio/test_minio.py
```

## Validación

- MinIO levanta sin errores
- Acceso a http://localhost:9001
- Buckets creados
- Python puede listar buckets
- Python puede subir y descargar archivos

## Código de ejemplo adicional

- Listar objetos en un bucket:

```python
resp = s3.list_objects_v2(Bucket="bronze")
print(resp.get("Contents", []))
```

- Crear un bucket desde Python:

```python
s3.create_bucket(Bucket="test-bucket")
```

## Resultado esperado

- Al finalizar este lab, deberías tener:
- MinIO ejecutándose localmente
- Buckets bronze/silver/gold creados
- Conexión Python <-> MinIO funcionando
- Archivos subidos y descargados correctamente
- Este es el primer componente del Lakehouse y base para Iceberg, Nessie, Spark y Dagster.
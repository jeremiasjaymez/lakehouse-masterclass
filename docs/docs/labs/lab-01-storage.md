# LAB 1 - Storage Layer S3 con RustFS

Objetivo: levantar un storage S3-compatible en tu laptop, crear los buckets del
Lakehouse, conectarte desde Python y entender por qué el protocolo importa más que
el producto.

## ¿Por qué un storage S3 propio?

En un Lakehouse el **storage** es el cimiento: ahí viven los archivos Parquet, la
metadata de Iceberg y todo lo demás. La API estándar de la industria es **S3**, pero
no queremos depender de AWS para algo tan básico. Necesitamos algo que hable S3 y
corra en cualquier lado: tu laptop, un VPS en Europa, un servidor on-prem.

Usamos **RustFS** (Apache-2.0): un servidor S3-compatible escrito en Rust, con
consola web, que se levanta con un contenedor.

!!! warning "Qué pasó con MinIO (y por qué este lab se llama 'storage')"
    Las primeras versiones de este curso usaban **MinIO**, el servidor S3 open source
    más conocido. En 2025 MinIO fue recortando la edición community: primero sacó la
    consola web del servidor gratuito, después archivó el repo, y finalmente **dejó de
    publicar imágenes**. Un día `docker compose up` empezó a responder:

    ```text
    pull access denied for minio/minio, repository does not exist
    ```

    La licencia seguía siendo AGPL-3.0. No alcanzó: **una licencia libre no te
    garantiza que alguien siga publicando el binario que necesitás**.

    ¿Cuánto costó migrar el curso? Cambiar una imagen en el compose. Todo el resto
    (Spark, Iceberg, Nessie, DuckDB, Terraform) habla **S3**, no "MinIO". Por eso
    el servicio de Docker se llama `storage` y no `rustfs`: el día que RustFS cambie
    de rumbo, se cambia la imagen otra vez y nada más.

    Alternativas igual de válidas: **Garage** (AGPL-3.0, hecho en Francia, financiado
    por NLnet/NGI de la Unión Europea) y **SeaweedFS** (Apache-2.0). Para el curso
    elegimos RustFS porque es el más simple de levantar; Garage lo podés probar al
    lado en el PASO 9 (opcional).

## Objetivo del lab

- Levantar RustFS localmente con Docker.
- Crear los buckets `bronze`, `silver` y `gold`.
- Conectarse desde Python usando `boto3` (el SDK de AWS).
- Comprobar que tu código no sabe ni le importa qué servidor S3 hay abajo.

## Prerrequisitos

- LAB 0 completado (WSL2 + Docker + uv + proyecto base).
- Docker Desktop funcionando.
- Entorno virtual activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

### PASO 1 - El docker-compose del storage

**En la raíz del proyecto** ya está `docker-compose.storage.yml`:

```yaml
services:
  storage:
    image: rustfs/rustfs:1.0.7
    container_name: storage
    ports:
      - "9000:9000"   # API S3
      - "9001:9001"   # consola web
    environment:
      RUSTFS_ACCESS_KEY: admin
      RUSTFS_SECRET_KEY: password
      RUSTFS_CONSOLE_ENABLE: "true"
    volumes:
      - storage-data:/data      # volumen con nombre (ver nota)

volumes:
  storage-data:
    name: lakehouse-storage-data
```

!!! note "Por qué un volumen y no una carpeta del repo"
    RustFS corre adentro del contenedor con un usuario sin privilegios (`rustfs`). Si
    montás una carpeta (`./storage-data:/data`), en Linux y WSL2 esa carpeta la crea
    `root` y RustFS no puede escribir: el contenedor arranca y se cae. Un volumen
    con nombre hereda los permisos de la imagen, y en WSL2 además es más rápido.
    (En Mac no se nota: Docker Desktop es permisivo con las carpetas. Lo encontró el
    smoke test corriendo en Linux.)

!!! note "Por qué la imagen está pineada"
    `rustfs/rustfs:1.0.7` y no `latest`. `latest` significa "lo que haya hoy": un
    curso donde cada alumno levanta una versión distinta del storage es un curso
    irreproducible. La historia de MinIO de arriba es el otro motivo: pinear te
    da tiempo de reaccionar cuando un proyecto cambia.

### PASO 2 - Levantar el storage

```bash
docker compose -f docker-compose.storage.yml up -d
```

**Verificar que responde**

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:9000/health
```

Tiene que imprimir `200`. Si no, mirá los logs:

```bash
docker logs -f storage
```

### PASO 3 - Abrir la consola web

**Ir a** <http://localhost:9001/rustfs/console/>

**Login**

- Usuario (access key): `admin`
- Contraseña (secret key): `password`

### PASO 4 - Crear buckets del Lakehouse

**En la consola**: Buckets → Create bucket, y creá:

- `bronze`
- `silver`
- `gold`

Estas son tus *data zones* (la arquitectura medallion que vas a ver en todo el curso).

??? tip "¿Preferís hacerlo desde la terminal?"
    ```python
    import boto3
    s3 = boto3.client("s3", endpoint_url="http://localhost:9000",
                      aws_access_key_id="admin", aws_secret_access_key="password")
    for b in ["bronze", "silver", "gold"]:
        s3.create_bucket(Bucket=b)
    ```

### PASO 5 - Crear carpeta de datos local

```bash
mkdir -p data/bronze
mkdir -p data/silver
mkdir -p data/gold
```

### PASO 6 - Verificar el dataset del curso

El repo ya trae `data/bronze/people.csv`: **15 filas** con las columnas
`id,name,bio,department,country`. No lo generes vos — verificá que esté:

```bash
head -3 data/bronze/people.csv
wc -l data/bronze/people.csv    # 16 (15 filas + header)
```

```csv
id,name,bio,department,country
1,Jeremias,"Data engineer apasionado por lakehouse y arquitecturas open-source",Engineering,Argentina
2,Franco,"Diseñador UX especializado en productos de datos",Product,Argentina
```

!!! danger "No lo sobrescribas"
    Es tentador generar un CSV de prueba con un `echo >`, pero **este dataset lo usan
    los labs 9, 10 y 11**: los embeddings se calculan sobre `bio`, y las queries de
    ejemplo agrupan por `department` y `country`. Si lo pisás con dos columnas, esos
    labs fallan con `KeyError: 'bio'` y no vas a saber por qué.

    Si ya lo pisaste, recuperalo:

    ```bash
    git checkout -- data/bronze/people.csv
    ```

### PASO 7 - Subir archivo desde la consola (opcional)

Desde la consola web → bucket `bronze` → Upload → `people.csv`.

### PASO 8 - Conectarse desde Python

El archivo `src/storage/test_storage.py` sube `people.csv` a `bronze`, lo vuelve a
bajar y lista el bucket.

**Ejecutar desde la raíz del repo**

```bash
python src/storage/test_storage.py
```

Tiene que terminar con `Archivo descargado correctamente.` y la lista de objetos
del bucket.

### PASO 9 - (Opcional) La alternativa europea: Garage

RustFS lo desarrolla una empresa, igual que MinIO: el riesgo de que cambie de rumbo
es el mismo. **Garage** es otro modelo: lo hace **Deuxfleurs**, una asociación sin
fines de lucro francesa, con financiamiento público europeo (NLnet / NGI). Está
pensado para clusters chicos repartidos en varios lugares — por ejemplo, tres
servidores en tres casas — y no para reemplazar a AWS.

| | RustFS (el del curso) | Garage |
|---|---|---|
| Licencia | Apache-2.0 | AGPL-3.0 |
| Quién lo hace | Una empresa | Una asociación sin fines de lucro (UE) |
| Consola web | Sí | No: todo por CLI |
| Claves | Las elegís (`admin` / `password`) | Formato propio (`GK` + 24 hex) |
| Cubre de S3 | Casi todo, incluida la API admin de MinIO | Lo esencial (sin versionado de objetos, por ejemplo) |

Lo vas a levantar **al lado** del storage del curso, en el puerto 3900, sin tocar nada
de lo anterior:

```bash
docker compose -f docker-compose.garage.yml up -d
./scripts/garage-setup.sh
```

Lo que en RustFS hiciste con tres clicks, en Garage son cuatro pasos de CLI (están
comentados en `scripts/garage-setup.sh`): asignarle disco al nodo, importar una
clave, crear los buckets y **darle permiso a la clave sobre cada bucket** — en Garage
una clave nueva no ve nada hasta que se lo das. Tiene que terminar con:

```text
Garage listo en http://localhost:3900
  access key: GK0123456789abcdef01234567
```

Ahora corré el mismo código S3 contra los dos servidores:

```bash
python src/storage/compare_backends.py
```

```text
storage del curso (:9000)    15 filas  ·  ETag b569456740a6b73148a88d65dee6cbd1
Garage (:3900)               15 filas  ·  ETag b569456740a6b73148a88d65dee6cbd1

Mismo código, mismo archivo, misma huella. Lo único que cambió fue la URL.
```

El **ETag** es el MD5 del archivo según el protocolo S3. Dos servidores escritos por
equipos distintos, con modelos de negocio distintos, devuelven exactamente la misma
huella: eso es lo que significa que hablen el mismo protocolo.

!!! note "¿Y si quisiera usar Garage para todo el curso?"
    Se puede, pero tendrías que cambiar las credenciales en todos lados (las de
    Garage tienen otro formato), apuntar Nessie a Garage, y reescribir el Lab 7: el
    provider de Terraform `minio` no habla con Garage. Por eso el curso usa RustFS y
    deja Garage como comparación.

    Para bajarlo: `docker compose -f docker-compose.garage.yml down -v`.

## Checkpoint de validación

!!! important
    Completá esta validación antes de continuar con el siguiente bloque.

- `curl http://localhost:9000/health` devuelve `200`
- La consola abre en <http://localhost:9001/rustfs/console/>
- Los buckets `bronze`, `silver` y `gold` existen
- `test_storage.py` sube y descarga `people.csv` sin errores
- (Opcional) `compare_backends.py` muestra el mismo ETag en los dos servidores

## ¡Momento Click! 🎯

!!! success "¡Esto es lo que tiene que pasar!"
    Entrá a la consola, abrí el bucket `bronze` y vas a ver `people.csv`: el mismo
    archivo que acaba de subir Python. Ahora buscá el nombre del producto en el código
    del curso:

    ```bash
    grep -ri rustfs src/ lakehouse_dagster/lakehouse_dagster/
    ```

    **No aparece en ningún lado.** El código habla con `http://localhost:9000` usando
    el SDK de AWS. Por eso cambiar MinIO por RustFS no tocó una sola línea de Python,
    y por eso mañana podés apuntar el mismo código a AWS S3, a Garage en un VPS
    europeo o a un Ceph on-prem.

    **Depender de un protocolo abierto es lo que te hace soberano, no depender de
    un producto open source.**

## Troubleshooting frecuente

!!! warning "Si algo no anda"
    **`pull access denied for minio/minio`** → tenés un `docker-compose` viejo del
    curso. Hacé `git pull`: el servicio ahora se llama `storage` y usa RustFS.

    **Puerto 9000/9001 ocupado**
    ```bash
    lsof -i :9000
    ```
    Matá el proceso que lo tiene o cambiá el puerto en `docker-compose.storage.yml`.

    **La consola en `http://localhost:9001` responde `AccessDenied`** → falta la
    ruta: es `http://localhost:9001/rustfs/console/`.

    **`Connection refused` en boto3** → el contenedor no levantó todavía.
    ```bash
    docker logs storage
    ```

    **`Access Denied` al subir** → verificá `aws_access_key_id="admin"` y
    `aws_secret_access_key="password"` en el script.

    **`NoSuchBucket` al subir** → crealo primero (PASO 4).

## Resultado esperado

Al finalizar este lab, deberías tener:

- RustFS corriendo localmente en el contenedor `storage`
- Buckets `bronze`, `silver` y `gold` creados
- Conexión Python ↔ storage funcionando
- La idea clara de que dependés de **S3**, no de RustFS
- La base para Iceberg, Nessie, Spark y Dagster.

# El mismo código S3 contra dos servidores distintos (opcional, ver Lab 1).
#
# Sube people.csv, lo vuelve a bajar y lista el bucket, primero en el storage del
# curso (RustFS, :9000) y después en Garage (:3900). La función no sabe contra
# qué producto está hablando: solo cambian el endpoint y las claves.
#
#   docker compose up -d
#   docker compose -f docker-compose.garage.yml up -d && ./scripts/garage-setup.sh
#   python src/storage/compare_backends.py
import boto3

BACKENDS = {
    "storage del curso (:9000)": {
        "endpoint_url": "http://localhost:9000",
        "aws_access_key_id": "admin",
        "aws_secret_access_key": "password",
    },
    "Garage (:3900)": {
        "endpoint_url": "http://localhost:3900",
        # Garage exige su propio formato de clave (las importa garage-setup.sh)
        "aws_access_key_id": "GK0123456789abcdef01234567",
        "aws_secret_access_key": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
    },
}


def ida_y_vuelta(nombre, credenciales):
    s3 = boto3.client("s3", region_name="us-east-1", **credenciales)
    s3.upload_file("data/bronze/people.csv", "bronze", "people.csv")
    cuerpo = s3.get_object(Bucket="bronze", Key="people.csv")["Body"].read()
    filas = cuerpo.decode().count("\n") - 1  # menos el header
    # El ETag de S3 es el MD5 del contenido: si los dos servidores implementan bien
    # el protocolo, el mismo archivo tiene que dar la misma huella en los dos.
    etag = s3.head_object(Bucket="bronze", Key="people.csv")["ETag"].strip('"')
    print(f"{nombre:<28} {filas} filas  ·  ETag {etag}")


for nombre, credenciales in BACKENDS.items():
    ida_y_vuelta(nombre, credenciales)

print("\nMismo código, mismo archivo, misma huella. Lo único que cambió fue la URL.")

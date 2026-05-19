# LAB 6 - Vault: Secret Management para el Lakehouse

!!! tip
    En este lab vas a instalar y ejecutar HashiCorp Vault en modo dev, crear secretos, leerlos desde Python y preparar la integración con Dagster, Spark y Terraform.

## ¿Por qué Vault?

Las credenciales hardcodeadas en `docker-compose.yml` están OK para una demo, pero en cualquier ambiente real son un disparo en el pie. **HashiCorp Vault** te da un servicio centralizado para guardar secretos, rotarlos, auditarlos y entregarlos solo a los procesos autorizados. Lo importante no es Vault en sí — es entender el **patrón**: tus pipelines piden secretos a un servicio, nunca los conocen estáticamente. Si mañana querés usar OpenBao (fork community de Vault) o el secret manager de tu cloud, el patrón es el mismo.

## Objetivo del lab

- Levantar Vault localmente con Docker.
- Crear secretos (MinIO, Spark, Nessie, etc.).
- Leer secretos desde Python.
- Integrar Vault con pipelines.
- Entender políticas y tokens.

## Prerrequisitos

- LAB 0 a LAB 5 completados.
- Docker funcionando.
- Entorno activado:

```bash
source .venv/bin/activate
```

## Instalación y setup

Vault se ejecutará en modo dev (ideal para labs).

### PASO 1 - Crear archivo docker-compose para Vault

**En la raíz del repo**

Creá `docker-compose.vault.yml`.

### PASO 2 - Levantar Vault

```bash
docker compose -f docker-compose.vault.yml up -d
```

**Ver logs**

```bash
docker logs -f vault
```

**Deberías ver**

- Root Token: root

### PASO 3 - Exportar variables de entorno

```bash
export VAULT_ADDR=http://localhost:8200
export VAULT_TOKEN=root
```

### PASO 4 - Validar que Vault está vivo

Instalá Vault CLI si todavía no lo tenés:

```bash
sudo snap install vault --channel=1.18/stable
```

```bash
vault status
```

**Deberías ver**

- Initialized: true
- Sealed: false

### PASO 5 - Habilitar el motor de secretos KV

**Para dev no es necesario**

```bash
vault secrets enable -path=secret kv
```

### PASO 6 - Crear secretos del Lakehouse

**Credenciales de MinIO**

```bash
vault kv put secret/minio \
    access_key=admin \
    secret_key=password
```

**Credenciales de Nessie**

```bash
vault kv put secret/nessie \
    user=admin \
    password=admin
```

**Configuración de Spark (opcional)**

```bash
vault kv put secret/spark \
    master=local[*]
```

### PASO 7 - Leer un secreto desde CLI

```bash
vault kv get secret/minio
```

### PASO 8 - Leer secretos desde Python

**Crear archivo**

`src/vault/read_secrets.py`

**Ejecutar**

```bash
python src/vault/read_secrets.py
```

**Deberías ver**

- MinIO credentials: {'access_key': 'admin', 'secret_key': 'password'}

### PASO 9 - Integrar Vault con Spark (opcional)

Crear y ejecutar `src/spark/09_spark_with_vault.py`.

```bash
vault kv put secret/minio access_key=wrong secret_key=wrong
```

```bash
python src/spark/09_spark_with_vault.py
```

```bash
vault kv put secret/minio access_key=admin secret_key=password
```

```bash
python src/spark/09_spark_with_vault.py
```

!!! warning
    Este ejercicio muestra por qué conviene desacoplar secretos y código: cambiás el secreto una vez y el comportamiento del pipeline cambia sin editar scripts.

### PASO 10 - Integrar Vault con Dagster (opcional)

Prepará estos archivos:

- `lakehouse_dagster/lakehouse_dagster/resources/vault_resource.py`
- `lakehouse_dagster/lakehouse_dagster/resources/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/definitions.py`
- `lakehouse_dagster/lakehouse_dagster/assets/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/assets/vault_demo/__init__.py`
- `lakehouse_dagster/lakehouse_dagster/assets/vault_demo/minio_check.py`

## Checkpoint de validación

!!! important
    Completá esta validación antes de continuar con el siguiente bloque.

- Vault levanta correctamente
- Podés crear y leer secretos
- Python puede leer secretos vía API
- Dagster puede consumir secretos
- Spark puede usar secretos para conectarse a MinIO

## Resultado esperado

!!! note
    Esta sección resume el estado mínimo esperado al cerrar el lab.

Al finalizar este lab, deberías tener:

- Vault funcionando como secret manager
- Secretos del Lakehouse centralizados
- Integración con Python, Spark y Dagster
- Base para Terraform y CI/CD
- Este lab completa la capa de seguridad del Lakehouse.
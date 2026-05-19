# Lakehouse Masterclass

> Masterclass open-source para construir un **Data Lakehouse** de punta a punta, sin depender de stacks propietarios ni de un único proveedor cloud.

[![Terraform](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/terraform.yml/badge.svg)](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/terraform.yml)
[![Python CI](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/python.yml/badge.svg)](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/python.yml)
[![Dagster](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/dagster.yml/badge.svg)](https://github.com/jeremiasjaymez/lakehouse-masterclass/actions/workflows/dagster.yml)

## ¿Qué vas a aprender?

A levantar un Lakehouse completo, reproducible y soberano, usando solo herramientas open-source que podés correr en tu máquina o en cualquier nube:

- **Storage**: MinIO (S3 compatible)
- **Table format**: Apache Iceberg (ACID, time-travel, schema evolution)
- **Catálogo**: Project Nessie (Git-like para datos: ramas, commits, merges)
- **Compute**: Apache Spark
- **Orquestación**: Dagster (assets, lineage, schedules)
- **Secretos**: HashiCorp Vault
- **IaC**: Terraform
- **CI/CD**: GitHub Actions
- **IA**: Ollama + SentenceTransformers (modelos locales)

## ¿Por qué este stack?

- **Soberanía tecnológica**: todo el stack es open-source y self-hostable. No dependés de Databricks, Snowflake ni de un cloud específico.
- **Portabilidad**: el mismo código corre en tu laptop, en un VPS europeo o en cualquier Kubernetes.
- **Educativo**: cada componente está aislado en su propio `docker-compose.*.yml` para que entiendas qué resuelve antes de integrarlo con el resto.

## Stack

```text
            +-----------+   +-----------+
            | Terraform |   |   Vault   |
            +-----+-----+   +-----+-----+
                  |               |
                  v               v
            +-----+---------------+-----+
            |          Dagster          |  <- orquestación
            +-----+---------------+-----+
                  |               |
                  v               v
+--------+   +----+-----+   +-----+-----+
|  IA    |<->|  Spark   |<->|  Nessie   |  <- catálogo versionado
+--------+   +----+-----+   +-----+-----+
                  |               |
                  v               v
            +-----+---------------+-----+
            |   Iceberg (tablas ACID)   |
            +------------+--------------+
                         v
                  +------+------+
                  |    MinIO    |  <- storage
                  +-------------+
```

## Cómo arrancar

1. Cloná el repo.
2. Seguí el [Lab 0 - Setup Global](docs/docs/labs/lab-00-setup-global.md) para preparar WSL2 + Docker + uv.
3. Avanzá lab a lab desde la [guía](docs/docs/guide.md).

## Estructura del repo

```text
docs/                  # MkDocs con la guía y los 11 labs
src/
  spark/               # Scripts Spark numerados por paso
  nessie/              # Branching/merging de Nessie
  vault/               # Lectura de secretos
  minio/, iceberg/, duckdb/
infra/terraform/       # Infra como código
lakehouse_dagster/     # Proyecto Dagster (assets, jobs, schedules)
data/                  # bronze/silver/gold de ejemplo
docker-compose.*.yml   # Un compose por servicio (MinIO, Nessie, Vault)
```

## Labs

| # | Lab | Tema |
|---|-----|------|
| 0 | [Setup global](docs/docs/labs/lab-00-setup-global.md) | WSL2 + Docker + uv |
| 1 | [MinIO](docs/docs/labs/lab-01-minio.md) | Storage S3-compatible |
| 2 | [Iceberg](docs/docs/labs/lab-02-iceberg.md) | Table format ACID |
| 3 | [Nessie](docs/docs/labs/lab-03-nessie.md) | Catálogo versionado |
| 4 | [Spark](docs/docs/labs/lab-04-spark.md) | Compute + ETL bronze→silver |
| 5 | [Dagster](docs/docs/labs/lab-05-dagster.md) | Orquestación |
| 6 | [Vault](docs/docs/labs/lab-06-vault.md) | Secret management |
| 7 | [Terraform](docs/docs/labs/lab-07-terraform.md) | Infra como código |
| 8 | [CI/CD](docs/docs/labs/lab-08-ci-cd.md) | GitHub Actions |
| 9 | [IA](docs/docs/labs/lab-09-ai.md) | Embeddings + LLM local |
| 10 | [Capstone](docs/docs/labs/lab-10-capstone.md) | Pipeline end-to-end |

## Audiencia

Data engineers con experiencia media a senior que quieran entender los **fundamentos** de un Lakehouse moderno sin envolverlos en una plataforma cerrada.

## Credenciales de demo

Las credenciales que aparecen en los `docker-compose.*.yml` (MinIO `admin`/`password`, Vault token `root`) son **solo para uso local en esta masterclass**. En producción nunca deben estar hardcodeadas — para eso existe el Lab 6 (Vault).

## Licencia

Apache-2.0

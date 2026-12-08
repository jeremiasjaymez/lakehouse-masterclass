# LAB 7 — Terraform: bootstrap declarativo del stack
#
# Qué hace este archivo:
#   1. Adopta los buckets bronze/silver/gold y crea platinum en RustFS
#   2. Siembra el secreto "s3" en Vault (el que leen Spark y Dagster)
#
# Qué NO hace: levantar contenedores.
# Para eso usá: docker compose up -d
# Después de eso, corrés: terraform apply
#
# Flujo completo:
#   docker compose up -d        ← infraestructura (contenedores)
#   terraform apply             ← estado inicial (buckets + secretos)
#   python src/spark/...        ← pipelines
#   dagster dev                 ← orquestación

terraform {
  required_version = ">= 1.5.0" # import {} blocks requieren 1.5+
  required_providers {
    minio = {
      source  = "aminueza/minio"
      version = "~> 2.0"
    }
    vault = {
      source  = "hashicorp/vault"
      version = "~> 4.0"
    }
  }
}

# Provider "minio" — habla la API admin de MinIO, que RustFS implementa.
# Asume docker compose ya corriendo en :9000
provider "minio" {
  minio_server   = var.minio_server
  minio_user     = var.minio_user
  minio_password = var.minio_password
  minio_ssl      = false
}

# Provider Vault — asume docker compose ya corriendo en :8200
provider "vault" {
  address = var.vault_addr
  token   = var.vault_token
}

# ─────────────────────────────────────────────
# A) Buckets del medallón
# ─────────────────────────────────────────────
#
# bronze/silver/gold ya existían antes de este paso — los import blocks
# le dicen a Terraform "adoptá este recurso, no lo crees de nuevo".
# Si el state se borra, el próximo apply re-importa solo.
# Buckets nuevos (ej: platinum) no necesitan import block: Terraform los crea.

import {
  to = minio_s3_bucket.bronze
  id = "bronze"
}

import {
  to = minio_s3_bucket.silver
  id = "silver"
}

import {
  to = minio_s3_bucket.gold
  id = "gold"
}

resource "minio_s3_bucket" "bronze" {
  bucket = "bronze"
  acl    = "private"
}

resource "minio_s3_bucket" "silver" {
  bucket = "silver"
  acl    = "private"
}

resource "minio_s3_bucket" "gold" {
  bucket = "gold"
  acl    = "private"
}

resource "minio_s3_bucket" "platinum" {
  bucket = "platinum"
  acl    = "private"
}

# ─────────────────────────────────────────────
# B) Credenciales S3 en Vault
#    Lo leen src/spark/09_spark_with_vault.py y el VaultResource de Dagster.
# ─────────────────────────────────────────────

# Nota: Vault en modo dev ya crea el mount "secret" automáticamente.
# No lo gestionamos con Terraform para no chocar con él.

resource "vault_kv_secret_v2" "s3_creds" {
  mount = "secret"
  name  = "s3"

  data_json = jsonencode({
    access_key = var.minio_user
    secret_key = var.minio_password
  })
}

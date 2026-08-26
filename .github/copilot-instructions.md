# Lakehouse Masterclass — Instrucciones para el asistente

## Contexto del proyecto
Repositorio educativo para una masterclass de Data Lakehouse. Stack:
Spark + Iceberg + Nessie + MinIO + Vault + Dagster, todo via docker-compose.

## Audiencia y tono
- Las respuestas y comentarios de código van en **español rioplatense informal**
  (vos, "che", "tirá", etc.).
- El público son data engineers con experiencia media; no explicar conceptos
  básicos de Spark/SQL/Python.
- Prioridad pedagógica: que cada paso tenga un "momento aha!" demostrable.

## Convenciones del repo
- Los scripts de Spark viven en `src/spark/NN_nombre.py` numerados por paso.
- Cada "paso opcional" (Vault, Terraform, etc.) NO debe modificar archivos
  anteriores — se agregan archivos nuevos para preservar el progreso pedagógico.
- Credenciales de demo: MinIO `admin`/`password`, Vault token `root`. No son
  secretos reales, está OK que aparezcan en docker-compose.
- Dagster usa API moderna: `ConfigurableResource`, no `@resource` legacy.
- Python: nada de type hints exhaustivos ni docstrings largos. Estilo de
  notebook educativo.
- Ruff es el linter, correrlo para evitar fallas en CI. Correr  `uvx ruff check . --fix` y `uvx ruff format -- .`

## Qué NO hacer
- No proponer refactors de archivos viejos "de paso".
- No agregar tests salvo que se pidan explícitamente.
- No generar archivos .md de documentación salvo pedido explícito.
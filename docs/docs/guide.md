# Lakehouse Masterclass

Esta guía funciona como índice de la masterclass y punto de entrada para todos los labs.

## ¿Por dónde empiezo?

| Si sos... | Leé, en este orden |
|---|---|
| **Alumno** | [Lab 0](labs/lab-00-setup-global.md) → cada lab en orden → el [Recorrido del alumno](appendix/student-runbook.md) como mapa y para chequear que vas bien. |
| **Instructor** | La [Guía de la cohorte](appendix/cohorte.md) (formato, pre-work, guion de las 4 sesiones) → corré `./scripts/smoke-test.sh` la semana antes → el runbook como guion técnico. |
| **Quien mantiene el material** | [Cómo se mantiene este curso](appendix/material-con-ia.md): `CLAUDE.md`, skills y smoke test. |

## El hilo conductor: un dataset, de punta a punta

Todo el curso sigue a **un solo archivo**, `data/bronze/people.csv` (15 personas con
una bio), y cada lab le agrega una capacidad. Si en algún momento te perdés, ubicá en
qué fila estás:

| Lab | Qué le pasa a `people.csv` | La pregunta que responde |
|---|---|---|
| 1 | Se sube a un bucket S3 (`bronze`) | ¿Dónde viven los datos, sin depender de un cloud? |
| 2 | Se vuelve una tabla Iceberg con snapshots | ¿Cómo tengo transacciones y time travel sobre archivos? |
| 3 | Pasa a `nessie.bronze.people`, con ramas | ¿Cómo pruebo cambios sin romper producción? |
| 4 | Spark la limpia en `nessie.silver.people` | ¿Cómo transformo, y cómo la encuentra otro motor (DuckDB)? |
| 5 | Dagster declara bronze → silver → gold y lo escribe en `nessie.gold.people` | ¿Quién corre qué, en qué orden, y qué depende de qué? |
| 6 | Las credenciales salen del código a Vault | ¿Dónde van los secretos? |
| 7 | Buckets y secretos pasan a ser código | ¿Cómo reconstruyo el entorno desde cero? |
| 8 | Cada cambio se valida en CI | ¿Cómo sé que no rompí nada? |
| 9 | La `bio` se vuelve un embedding en `nessie.silver.people_embeddings` | ¿Cómo agrego IA sin sacar los datos del Lakehouse? |
| 10 | Todo junto, de punta a punta | ¿Puedo explicar el sistema completo? |
| 11 | La documentación del curso se indexa en `nessie.gold.knowledge_chunks` | ¿Puede el Lakehouse ser mi vector store? |

## Modos de uso

Hay dos formas de recorrer el material según el contexto:

### Modo curso en vivo (instructor + alumnos)

Ideal para workshops presenciales o sesiones sincrónicas de 4-8 horas.

- El instructor levanta el stack completo antes de empezar (`docker compose up -d`).
- Cada lab se recorre en conjunto: el instructor ejecuta, los alumnos replican.
- **Foco**: los momentos AHA de cada lab. Cada paso tiene un resultado visible concreto.
- Podés saltear los labs opcionales (7-Terraform, 8-CI/CD) si el tiempo es justo.
- Duración estimada: Labs 0-6 en 4 h, Labs 7-11 en otras 3 h.

!!! danger "Pre-work obligatorio para los alumnos"
    Mandá esto **antes** de la sesión. Son ~10 GB de descargas que no querés hacer
    en vivo sobre el wifi de una sala:

    1. Lab 0 completo (WSL2 + Docker + uv + `uv sync`).
    2. `ollama pull llama3.1:8b` y `ollama pull nomic-embed-text:v1.5` (PASO 11 del Lab 0).
    3. Un `docker compose pull` para bajar RustFS, Nessie y Vault.
    4. Una corrida de `python src/spark/01_test_spark.py`, que cachea ~300 MB de
       jars en `~/.ivy2/`.

### Modo self-paced (autoguiado)

Ideal para estudio individual a tu ritmo.

- Seguí los labs en orden: cada uno asume que el anterior está completo.
- Antes de cada lab, verificá que los servicios del anterior siguen corriendo con `docker ps`.
- Si algo no funciona, revisá la sección **Troubleshooting** al final de cada lab.
- Para profundizar, cada lab tiene referencias opcionales y código extra comentado.
- No te saltes el Lab 10 (Capstone): es donde todas las piezas encajan y el sistema cobra sentido.

!!! tip "¿Querés la secuencia exacta, comando por comando?"
    El [Recorrido del alumno](appendix/student-runbook.md) es el runbook completo:
    todos los comandos en orden, qué tenés que ver en cada uno, y cuánto tarda cada
    bloque. Sirve para hacer el curso entero de punta a punta y verificar que todo
    funciona.

!!! tip "Consejo para ambos modos"
    Antes de arrancar cualquier lab, activá el entorno virtual:
    ```bash
    source .venv/bin/activate
    ```
    Y verificá que los servicios necesarios están corriendo:
    ```bash
    docker ps
    ```

!!! warning "Desde el Lab 4, Nessie es obligatorio"
    Los Labs 0-2 solo necesitan RustFS. A partir del Lab 3 el curso usa **Nessie como
    catálogo Iceberg REST**, y todas las tablas pasan a llamarse
    `nessie.<namespace>.<tabla>`. Como Nessie administra el warehouse en S3,
    **necesita RustFS corriendo**: levantá siempre RustFS primero, o usá
    `docker compose up -d` que arranca los tres servicios juntos.

## Cómo navegar

- Empezá por [Lab 0](labs/lab-00-setup-global.md).
- Avanzá en orden: cada lab usa el anterior como base.
- Usá esta página para ubicarte y la plantilla común para escribir nuevos labs.

## Índice de labs

- [Lab 0 - Setup Global del Entorno](labs/lab-00-setup-global.md)
- [Lab 1 - Storage Layer con RustFS](labs/lab-01-storage.md)
- [Lab 2 - Iceberg: Tablas ACID sobre RustFS](labs/lab-02-iceberg.md)
- [Lab 3 - Nessie: Catálogo y Versionado de Datos](labs/lab-03-nessie.md)
- [Lab 4 - Spark: Compute Layer sobre Iceberg + RustFS](labs/lab-04-spark.md)
- [Lab 5 - Dagster: Orquestación Moderna del Lakehouse](labs/lab-05-dagster.md)
- [Lab 6 - Vault: Secret Management para el Lakehouse](labs/lab-06-vault.md)
- [Lab 7 - Terraform: Infraestructura como Código](labs/lab-07-terraform.md)
- [Lab 8 - CI/CD: GitHub Actions para el Lakehouse](labs/lab-08-ci-cd.md)
- [Lab 9 - IA Aplicada al Lakehouse](labs/lab-09-ai.md)
- [Lab 10 - Capstone Project](labs/lab-10-capstone.md)

## Bonus avanzado

- [Lab 11 - RAG local sobre el Lakehouse](labs/lab-11-rag.md)

## Apéndice

- [Recorrido del alumno (runbook paso a paso)](appendix/student-runbook.md)
- [Guía de la cohorte (instructor)](appendix/cohorte.md)
- [Cómo documentar el proyecto](appendix/project-documentation.md)
- [Tests para Assets de Dagster](appendix/testing-dagster.md)
- [Cómo se mantiene este curso (con IA)](appendix/material-con-ia.md)

## Plantilla base de cada lab

!!! note
    Usá las notas como guía rápida, los warnings para limitaciones reales y los
    checkpoints de validación antes de avanzar al siguiente lab.

Todos los labs siguen la misma estructura, para que sepas siempre dónde mirar:

| Sección | Para qué está |
|---|---|
| **¿Por qué X?** | Qué problema resuelve la herramienta. Si no te convence, el lab no te va a servir. |
| **Objetivo del lab** | Qué vas a tener andando al final. |
| **Prerrequisitos** | Qué labs y qué software necesitás antes de arrancar. |
| **PASO 1, 2, 3...** | La secuencia ejecutable. Los pasos están numerados y son ordenados. |
| **Checkpoint de validación** | La lista de chequeo. Si algo no da, no sigas al lab siguiente. |
| **¡Momento Click! 🎯** | El experimento que hace visible lo que la herramienta resuelve. **No lo saltees**: es la parte que no podés leer en la documentación oficial. |
| **Troubleshooting frecuente** | Los errores que efectivamente aparecen, con su fix. |
| **Resultado esperado** | El estado mínimo con el que cerrás el lab. |

!!! tip "Si tenés poco tiempo"
    Leé el **¿Por qué X?**, corré los PASOS y hacé el **Momento Click**. Con eso te
    llevás el 80% del valor de cada lab.

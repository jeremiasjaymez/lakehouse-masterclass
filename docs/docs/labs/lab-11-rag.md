# LAB 11 - Bonus avanzado: RAG local sobre el Lakehouse

!!! tip
    En este bonus lab vas a convertir la documentación de la masterclass en una base de conocimiento consultable con RAG, guardando chunks y embeddings en Iceberg.

!!! note
    Este bonus lab mantiene el foco en RAG sobre Iceberg. No vamos a sumar vector DB, Dagster ni agentes: la idea es ver el patrón completo con las piezas que ya trae la masterclass.

## ¿Por qué RAG sobre el Lakehouse?

Un LLM local puede responder preguntas generales, pero no conoce tu repo ni tus decisiones de arquitectura. RAG cambia eso: primero recupera fragmentos relevantes de tu documentación y recién después le pide al modelo que responda usando ese contexto.

El momento AHA de este lab es ver que el Lakehouse no solo sirve para datos analíticos: también puede guardar conocimiento documentado, versionado y listo para alimentar una app de IA.

## Objetivo del lab

- Comparar una respuesta de LLM sin RAG contra una respuesta con RAG.
- Leer la documentación de la masterclass como corpus.
- Partir Markdown en chunks por secciones.
- Generar embeddings locales con Ollama.
- Guardar el índice RAG en una tabla Iceberg.
- Hacer retrieval semántico con Spark/Python.
- Responder preguntas mostrando fuentes recuperadas.

## Prerrequisitos

- LAB 0 a LAB 10 completados.
- RustFS funcionando.
- Iceberg funcionando.
- Spark funcionando.
- Ollama instalado y corriendo.
- Modelos descargados:

```bash
ollama pull nomic-embed-text:v1.5
ollama pull llama3.1:8b
```

- Entorno activado:

```bash
source .venv/bin/activate
```

## Corpus del RAG

El corpus es la biblioteca que el RAG puede consultar. En este lab vamos a indexar solo documentación principal de la masterclass:

```text
docs/docs/guide.md
docs/docs/labs/*.md
```

No vamos a indexar:

- `docs/site/`, porque es HTML generado por MkDocs.
- `README.md`, para evitar duplicar contenido.
- `docs/docs/appendix/`, porque son temas laterales.
- `src/`, porque RAG sobre código es otro problema.

## Tabla Iceberg del índice RAG

El índice se guarda en:

```text
nessie.gold.knowledge_chunks
```

Schema esperado:

```text
chunk_id STRING
source_path STRING
section_title STRING
chunk_index INT
chunk_text STRING
embedding ARRAY<FLOAT>
ingestion_ts TIMESTAMP
```

`chunk_id` es el DNI reproducible de cada fragmento. Se calcula de forma determinística con el path, la sección, el índice y el texto del chunk. Si el contenido no cambia, el ID vuelve a salir igual.

### PASO 1 - Probar el LLM sin RAG

Primero tirá una pregunta sin darle contexto del repo al modelo:

```bash
python src/ai/ask_llm_without_rag.py "¿En qué lab se configura Nessie?"
```

La respuesta puede sonar razonable, pero no está grounded en la documentación real de la masterclass. Ese es el problema que RAG viene a resolver.

### PASO 2 - Ver cómo se segmentará (chunks) la documentación

Ejecutá el chunker para revisar qué fragmentos salen del corpus:

```bash
python src/ai/rag_chunk_docs.py
```

El chunking usa esta regla:

- Primero separa por headings Markdown (`#`, `##`, `###`).
- Conserva `source_path` y `section_title`.
- Si una sección es muy larga, la divide por tamaño.
- Cada chunk recibe un `chunk_id` determinístico.

### PASO 3 - Crear el índice RAG en Iceberg

Este script lee los Markdown, genera embeddings con `nomic-embed-text` y guarda todo en Iceberg:

```bash
python src/spark/13_save_rag_index_iceberg.py
```

Salida esperada:

```text
Tabla gold_knowledge_chunks guardada con N chunks
```

### PASO 4 - Preguntar con RAG

Ahora hacé la misma pregunta, pero recuperando contexto desde Iceberg:

```bash
python src/spark/14_rag_answer_from_iceberg.py "¿En qué lab se configura Nessie?"
```

Salida esperada:

```text
Pregunta:
¿En qué lab se configura Nessie?

Respuesta:
...

Fuentes recuperadas:
1. docs/docs/labs/lab-03-nessie.md :: sección (score=...)
2. docs/docs/labs/lab-10-capstone.md :: sección (score=...)
3. docs/docs/guide.md :: sección (score=...)
```

El modelo ya no responde desde su entrenamiento: responde con chunks recuperados del Lakehouse, y te muestra de dónde los sacó. Guardate la comparación, que la retomamos en el Momento Click.

### PASO 5 - Ajustar cuántos chunks se recuperan

Por defecto se recuperan 3 chunks (`top_k=3`). Podés cambiarlo con `--top-k`:

```bash
python src/spark/14_rag_answer_from_iceberg.py "¿Cómo conecto Spark con Iceberg?" --top-k 5
```

Más contexto no siempre significa mejor respuesta. Si traés chunks de más, podés meter ruido. Si traés chunks de menos, puede faltar evidencia.

## Checkpoint de validación

!!! important
    Completá esta validación para confirmar que el RAG quedó funcionando de punta a punta.

- El LLM responde sin RAG usando `ask_llm_without_rag.py`.
- El chunker encuentra documentos en `docs/docs/guide.md` y `docs/docs/labs/*.md`.
- La tabla `nessie.gold.knowledge_chunks` se crea correctamente.
- La CLI con RAG responde preguntas y muestra fuentes.
- Las fuentes recuperadas tienen sentido para la pregunta.

## ¡Momento Click! 🎯

!!! success "Tu índice vectorial tiene historial de Git"

    **Primero, el contraste obvio.** Misma pregunta, dos veces:

    ```bash
    python src/ai/ask_llm_without_rag.py "¿En qué lab se configura Nessie?"
    python src/spark/14_rag_answer_from_iceberg.py "¿En qué lab se configura Nessie?"
    ```

    `llama3.1` no tiene la menor idea de que tu masterclass existe, así que el
    primero o se lo inventa con total seguridad, o te dice que no sabe. En nuestra
    corrida pasó lo segundo:

    ```text
    Respuesta sin RAG:
    Lo siento, pero no tengo información sobre la configuración de Nessie en un lab
    de Data Lakehouse. [...]
    ```

    El segundo contesta **con fuentes**, y las fuentes son archivos de tu repo:

    ```text
    Respuesta:
    Se configura Nessie en el lab 3.

    Fuentes recuperadas:
    1. docs/docs/labs/lab-03-nessie.md :: LAB 3 - Nessie: Catálogo y Versionado de Datos (score=0.786)
    2. docs/docs/labs/lab-03-nessie.md :: Objetivo del lab (score=0.766)
    ```

    **Pero el click de verdad es este:** tu índice vectorial es una tabla Iceberg.
    Preguntale cosas con SQL:

    ```python
    spark.sql("""
        SELECT source_path, COUNT(*) AS chunks
        FROM nessie.gold.knowledge_chunks
        GROUP BY source_path ORDER BY chunks DESC
    """).show(truncate=False)
    ```

    Ahora volvé a indexar (`python src/spark/13_save_rag_index_iceberg.py`) y mirá el
    log de Nessie:

    ```bash
    curl -s "http://localhost:19120/api/v2/trees/main/history?max-records=2" \
      | grep -oE '"(hash|message)" *: *"[^"]*"'
    ```

    ```text
    "hash" : "003922f242b92e097bd6ae2cccfa5d1e34756e4d0549816368c3c4111594119e"
    "message" : "Update ICEBERG_TABLE gold.knowledge_chunks"
    "hash" : "170dcdf55a2f77e4a848b37d913d723701deca9ad37a47a1c0bb44d262ca0efd"
    "message" : "Create ICEBERG_TABLE gold.knowledge_chunks"
    ```

    Cada indexado es un commit. Con el hash del commit viejo, abrís una sesión de
    Spark **parada en ese momento** (corrélo desde `src/spark/`, con tu hash):

    ```python
    from utils import get_spark_with_nessie

    spark = get_spark_with_nessie("rag-hoy", ref="main")
    spark.sql("SELECT snapshot_id, committed_at FROM nessie.gold.knowledge_chunks.snapshots").show()
    spark.stop()

    spark = get_spark_with_nessie("rag-antes", ref="main@170dcdf55a2f77e4a848b37d913d723701deca9ad37a47a1c0bb44d262ca0efd")
    spark.sql("SELECT snapshot_id, committed_at FROM nessie.gold.knowledge_chunks.snapshots").show()
    ```

    ```text
    +-------------------+-----------------------+
    |snapshot_id        |committed_at           |
    +-------------------+-----------------------+
    |3071951371316471315|2026-12-08 22:41:40.469|     <- main hoy
    +-------------------+-----------------------+
    +-------------------+-----------------------+
    |snapshot_id        |committed_at           |
    +-------------------+-----------------------+
    |5467757588245887985|2026-12-08 22:31:31.285|     <- main@170dcdf...
    +-------------------+-----------------------+
    ```

    !!! note "Fijate: cada vez ves UN solo snapshot"
        En el Lab 2 (catálogo `hadoop`) la tabla acumulaba snapshots y viajabas entre
        ellos. Con Nessie no: cada commit guarda solo el snapshot actual de la tabla, y
        **el historial vive en los commits de Nessie**. Por eso el time travel acá no
        es `VERSION AS OF <snapshot>` sino `ref="main@<hash>"`: viajás con el catálogo
        entero, todas las tablas juntas en el mismo instante, no tabla por tabla.

    ---

    Frená acá. **Tu índice RAG tiene time travel.**

    Eso significa que podés responder preguntas que en un vector DB tradicional son
    difíciles o directamente imposibles:

    - *"¿Por qué el bot respondió esto la semana pasada?"* → abrís el catálogo en el
      commit de esa fecha y reproducís el retrieval **exacto**.
    - *"¿Qué cambió en el índice cuando reescribí el Lab 7?"* → un diff entre dos
      commits.
    - *"Quiero probar un chunking nuevo sin romper el que anda"* → lo indexás en una
      rama de Nessie, comparás las respuestas de las dos ramas, y mergeás solo si
      mejoró.

    Ese último punto es el que cierra el curso entero: **A/B testing de una
    estrategia de RAG usando ramas de datos.** Es exactamente el mismo mecanismo que
    usaste en el Lab 3 para un `UPDATE` en una tabla de 15 filas.

    Un vector DB dedicado te da búsqueda ANN más rápida. Lo que no te da es
    versionado, auditoría, time travel ni transacciones — y para un corpus de
    documentación interna, casi siempre importa más lo segundo.

## Troubleshooting frecuente

!!! warning "Si algo no anda"
    **`TABLE_OR_VIEW_NOT_FOUND: nessie.gold.knowledge_chunks`** → falta indexar, o
    falta el namespace:

    ```bash
    python src/spark/13_save_rag_index_iceberg.py
    ```

    **El chunker no encuentra documentos** → `find_corpus_files()` busca en
    `docs/docs/`, relativo al **cwd**. Corré los scripts desde la raíz del repo.

    **Las fuentes recuperadas no tienen nada que ver con la pregunta** → probá subir
    el contexto con `--top-k 5`. Si sigue mal, reindexá: cambiaste la documentación
    y el índice quedó viejo (los `chunk_id` son determinísticos, pero la tabla no se
    actualiza sola).

    **El retrieval tarda cada vez más** → `14_rag_answer_from_iceberg.py` hace
    `.collect()` de **toda** la tabla y calcula la similitud en Python. Es brute
    force a propósito: con unos cientos de chunks va bien y se entiende de una
    lectura. Con decenas de miles vas a querer un índice ANN — ese es justamente el
    límite que te muestra cuándo un vector DB empieza a valer la pena.

    **`No encontré evidencia suficiente en la documentación indexada`** → no es un
    error: es el prompt haciendo su trabajo. Preferimos que diga "no sé" antes que
    inventar. Si pasa con preguntas que sí están cubiertas, subí `--top-k`.

    **Respuestas en inglés** → `llama3.1` a veces ignora la instrucción de idioma.
    Volvé a correrlo o reforzá la línea de español en `build_rag_prompt()`.

## Resultado esperado

Al finalizar este bonus lab, deberías tener:

- Documentación convertida en chunks semánticos.
- Embeddings locales generados con Ollama.
- Índice RAG guardado en Iceberg.
- Retrieval semántico con Spark/Python.
- CLI de preguntas y respuestas con fuentes visibles.
- Una diferencia clara entre llamar a un LLM y construir una respuesta grounded con RAG.

## Ideas para extender

Si querés llevar esto a otra masterclass o a una segunda iteración, podés explorar:

- Indexar metadata de tablas Iceberg.
- Combinar RAG documental con SQL generation.
- Agregar reranking.
- Comparar brute force contra un vector DB.
- Evaluar respuestas con un set de preguntas esperado.
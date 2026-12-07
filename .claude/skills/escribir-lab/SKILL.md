---
name: escribir-lab
description: Escribir un lab nuevo o revisar/mejorar uno existente de la masterclass (docs/docs/labs/), siguiendo la plantilla del curso y verificando cada salida corriéndola de verdad. Usalo cuando pidan crear, reescribir, ampliar o revisar un lab, un PASO, un checkpoint o un Momento Click.
---

# Escribir o revisar un lab

La regla que manda sobre todas las demás: **ninguna salida en un lab se escribe de
memoria.** Si el lab dice "tenés que ver X", corriste el comando y viste X.

## 1. Antes de escribir

- Leé `CLAUDE.md` (convenciones, catálogo único, licencias) y el lab anterior y el
  siguiente al que vas a tocar: el hilo conductor es el dataset `data/bronze/people.csv`
  viajando de bronze a gold y a la IA. Un lab nuevo tiene que **continuar ese viaje**,
  no arrancar con datos propios.
- Preguntate cuál es el **momento aha!**: algo que el alumno ve en pantalla y que no
  podría ver leyendo la documentación oficial. Si no lo encontrás, el lab no está listo
  para escribirse.

## 2. Plantilla (en este orden, sin saltear secciones)

1. `# LAB N - Título`
2. `## ¿Por qué X?` — el problema, no la herramienta. Si aplica, la licencia y el
   modelo de negocio del proyecto (ver Labs 1, 6 y 7).
3. `## Objetivo del lab` — qué queda andando al final.
4. `## Prerrequisitos` — labs y software.
5. `### PASO 1 ...` numerados. **Nunca renumeres los PASOS de un lab existente**: si
   agregás uno, va al final (o como bonus).
6. `## Checkpoint de validación` — lista verificable, con el texto exacto de salida.
7. `## ¡Momento Click! 🎯` — dentro de `!!! success`.
8. `## Troubleshooting frecuente` — solo errores que **viste**, con el mensaje real.
9. `## Resultado esperado`.

## 3. Audiencia: básico-intermedio (con seniors mirando)

- Asumí SQL y Python. No expliques qué es un DataFrame.
- Sí explicá, en una o dos frases, cada concepto de Lakehouse la primera vez que
  aparece (snapshot, catálogo, namespace, asset, embedding). Una analogía corta vale más
  que un párrafo.
- Para el senior: cerrá cada lab diciendo **con qué pieza anterior se conecta** esto.
- Español rioplatense informal (vos, tirá, fijate). Comentarios de código: el porqué.

## 4. Código

- Spark siempre con `get_spark_with_nessie(app, ref=...)` de `src/spark/utils.py`.
  `get_spark()` es solo para el Lab 2.
- Script nuevo = número siguiente en `src/spark/NN_nombre.py`. No toques los viejos.
- `CREATE NAMESPACE IF NOT EXISTS` antes de escribir.
- Imágenes Docker pineadas por tag, nunca `latest`.
- Ningún nombre de producto de storage en el código: se habla con "el storage S3"
  en `localhost:9000` (el Momento Click del Lab 1 depende de eso).

## 5. Verificar antes de dar por terminado

1. Corré cada PASO del lab en orden y copiá las salidas reales al markdown.
2. Si el lab agrega o cambia un checkpoint, actualizá **en el mismo cambio**:
   - `docs/docs/appendix/student-runbook.md` (el bloque correspondiente)
   - `scripts/smoke-test.sh` (un `check` con el texto que esperás ver)
3. Si agregaste una página, sumala al `nav` de `docs/mkdocs.yml`.
4. Corré el skill `verificar-curso`.

## Señales de que algo está mal

- Un checkpoint que dice "debería funcionar" o "verificá que ande" sin texto concreto.
- Un Momento Click que es una explicación en vez de algo que se ejecuta y se ve.
- Una salida con números redondos que nadie corrió (`200 chunks`, `0 al 9`).

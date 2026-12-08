# Cómo se mantiene este curso (con IA)

Este curso se escribe y se mantiene con ayuda de un asistente de IA (Claude Code).
No lo escondemos: es parte del contenido. La pregunta interesante no es *si* usar IA,
sino **qué ponés alrededor para poder confiar en lo que produce.**

!!! tip "La regla que sostiene todo"
    **La IA propone, el smoke test decide.** Ninguna salida de un lab se escribe de
    memoria, ni por una persona ni por un modelo: se corre, y se copia lo que salió.

## Las tres piezas

| Pieza | Dónde | Qué hace |
|---|---|---|
| **Instrucciones del proyecto** | `CLAUDE.md` | La línea editorial: audiencia, tono, convenciones del código, qué no hacer. El asistente lo lee siempre. |
| **Skills** | `.claude/skills/` | Recetas para tareas que se repiten: escribir un lab, verificar el curso, cambiar un componente del stack. |
| **Smoke test** | `scripts/smoke-test.sh` + `.github/workflows/smoke.yml` | Corre el curso entero y chequea cada checkpoint. Es el árbitro: si da rojo, el cambio no está terminado. |

Las dos primeras le dicen a la IA *cómo* trabajar. La tercera **verifica** que lo
haya hecho bien. Sin la tercera, las otras dos son buenas intenciones.

## Los skills del repo

- **`escribir-lab`** — la plantilla de los labs, la audiencia, y la obligación de
  correr cada paso y copiar la salida real. También obliga a actualizar runbook y
  smoke test en el mismo cambio.
- **`verificar-curso`** — lint, tests, build de la documentación y smoke test, en ese
  orden, y cómo clasificar una falla (upstream, estado o material).
- **`cambiar-componente`** — qué hacer cuando una pieza del stack cambia de licencia
  o deja de publicar imágenes. Nació de un caso real: la migración de MinIO a RustFS
  (ver el [Lab 1](../labs/lab-01-storage.md)).

Con Claude Code se invocan por nombre (`/escribir-lab`) o se activan solos cuando la
tarea coincide con su descripción. Son markdown plano: cualquier otro asistente, o una
persona, los puede leer como checklist.

## ¿Por qué son públicos?

Porque no tienen nada secreto y sí tienen algo para enseñar:

- **Coherencia.** Un curso sobre soberanía y herramientas abiertas que esconde cómo
  se hace estaría predicando una cosa y haciendo otra.
- **El valor no está en el prompt.** Está en el criterio (qué es un buen Momento
  Click, cuándo una licencia es un problema) y en la verificación. Copiar los skills
  sin el smoke test no te da un curso que funcione.
- **Es una habilidad que el alumno se lleva.** Usar IA para data engineering sin que
  te mienta es, en sí, un tema de este curso.

Lo que **no** va al repo: datos de alumnos y postulaciones, feedback individual,
precios o acuerdos. Eso vive fuera de git.

## Usalo en tu capstone

El mismo patrón sirve para tu proyecto final del [Lab 10](../labs/lab-10-capstone.md):

1. Escribí un `CLAUDE.md` corto con las reglas de tu pipeline (qué catálogo, qué
   naming, qué no tocar).
2. Escribí **primero** el check que demuestra que funciona (un script que corre y
   espera un texto concreto).
3. Recién después pedile a la IA que te ayude a construirlo, y no aceptes nada que no
   pase el check.

!!! success "¡Momento Click! 🎯"
    Abrí `scripts/smoke-test.sh` y buscá `Jeremias DEV`. Es el mismo texto que el
    [Lab 3](../labs/lab-03-nessie.md) te pide mirar en pantalla. El checkpoint que
    lee una persona y el que verifica la máquina **son el mismo**: por eso el
    material no se puede desincronizar del código sin que el CI se ponga en rojo.

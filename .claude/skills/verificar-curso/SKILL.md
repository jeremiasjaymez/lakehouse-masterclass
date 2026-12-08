---
name: verificar-curso
description: Verificar que la masterclass funciona de punta a punta antes de dar un cambio por terminado, antes de una cohorte o cuando algo "dejó de andar". Corre el smoke test, el lint pineado, los tests de Dagster y el build estricto de la documentación, e interpreta las fallas.
---

# Verificar el curso

Un cambio en este repo no está terminado hasta que estas cuatro cosas dan verde.
Correlas en este orden (de la más barata a la más cara) y frená en la primera que falle.

```bash
uvx ruff@0.15.14 check . --fix && uvx ruff@0.15.14 format .
(cd lakehouse_dagster && uv run --extra dev pytest -q)
(cd docs && uv run --project .. --group docs mkdocs build --strict)
./scripts/smoke-test.sh --yes
```

- Ruff **siempre** con la versión pineada: sin pin baja la última y discrepa con CI.
- El smoke test resetea el estado derivado (tablas, ramas, secretos). Avisale al usuario
  antes si tiene algo a medio hacer en Nessie.
- El smoke test necesita Docker y Java 17. Si no hay Java en la máquina, se puede bajar
  un JDK portable al directorio temporal y exportar `JAVA_HOME` solo para esa corrida,
  sin instalar nada en el sistema.
- Los bloques de IA corren solo si Ollama responde en `:11434` con `nomic-embed-text:v1.5`
  y `llama3.1:8b`. Si se saltearon, decilo explícitamente en el resumen: **no** es lo mismo que "pasó".

## Cuando algo falla

1. Leé el log que indica el smoke test (`.smoke-logs/NN-...log`), no solo la última línea.
2. Clasificá la falla:
   - **Upstream**: una imagen o un jar que ya no se puede bajar (`pull access denied`,
     `not found`). No es un bug del curso: usá el skill `cambiar-componente`.
   - **Estado**: algo que quedó de una corrida anterior (ramas, tablas). Corré
     `./scripts/reset-environment.sh --yes` y repetí.
   - **Material**: el lab promete una salida que el código no produce. Arreglá el que
     esté mal (el código o el texto) y actualizá runbook + smoke test juntos.
3. Nunca "arregles" una falla aflojando el texto que espera el `check`. El texto del
   smoke test es el mismo que le pedimos ver al alumno: si cambia, cambia en el lab.

## Resumen para el usuario

Reportá: qué corriste, cuántos checkpoints dieron verde, qué se salteó y por qué, y
cualquier cosa que hayas tenido que cambiar para que pase.

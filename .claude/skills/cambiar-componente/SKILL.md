---
name: cambiar-componente
description: Reemplazar o actualizar una pieza del stack de la masterclass (una imagen Docker, un servicio, una librería o un provider) — por ejemplo cuando un proyecto deja de publicar imágenes, cambia de licencia o sale una versión nueva. Cubre elegir la alternativa, pinearla, migrar las referencias y contarlo en el curso.
---

# Cambiar un componente del stack

Esto ya pasó: MinIO dejó de publicar imágenes y el curso migró a RustFS. Ese caso es
el modelo a seguir (ver el Lab 1 y el commit que lo hizo).

## 1. Elegir la alternativa

Criterios, en orden:

1. **Licencia OSI de verdad** (Apache-2.0, MIT, MPL-2.0, AGPL-3.0). BUSL, SSPL y
   similares no son open source: si no hay alternativa, se enseña de frente como
   Vault y Terraform.
2. **Habla un protocolo abierto** que el resto del stack ya use (S3, Iceberg REST,
   SQL). Eso es lo que hace que el cambio sea de una línea.
3. **Se levanta con un contenedor y poca configuración.** El curso corre en una laptop
   de un alumno básico-intermedio.
4. **Publica imágenes con tags versionados** y tiene actividad reciente.
5. Soberanía: preferí proyectos con gobernanza abierta o fundaciones, y mencioná
   alternativas europeas cuando existan (el curso se da en Europa y Latinoamérica).

Probá que la imagen **se puede bajar** (`docker pull <imagen>:<tag>`) antes de escribir
una línea.

## 2. Migrar

- Pineá el tag exacto. Nunca `latest`.
- Nombre de servicio **genérico por función** (`storage`, no `rustfs`): el próximo
  cambio tiene que ser solo la imagen.
- `git grep -i <nombre-viejo>` y revisá cada aparición. Distinguí:
  - identificadores que son del protocolo o de un provider externo (ej. el provider de
    Terraform `aminueza/minio` se sigue llamando `minio`) → quedan, con un comentario;
  - prosa y nombres propios del curso → se cambian;
  - el código en `src/` y `lakehouse_dagster/` no debería nombrar el producto.
- Actualizá la tabla de licencias del `README.md`.

## 3. Contarlo en el curso

Un cambio de componente es contenido, no un detalle: agregá en el `¿Por qué X?` del lab
correspondiente qué pasó, cuánto costó migrar y qué alternativas había. Es el mismo
patrón que el bloque de licencias de los Labs 6 y 7.

## 4. Verificar

Corré el skill `verificar-curso` completo. Un componente nuevo sin smoke test en verde
no está migrado.

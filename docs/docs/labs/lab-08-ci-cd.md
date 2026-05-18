# LAB 8 - CI/CD: GitHub Actions para el Lakehouse

Objetivo: crear pipelines CI/CD que validen Terraform, ejecuten tests, validen Dagster y preparen despliegues automáticos del Lakehouse.

## Objetivo del lab

- Crear workflows de GitHub Actions.
- Validar Terraform (fmt, init, plan).
- Ejecutar tests de Python.
- Validar assets de Dagster.
- Preparar pipeline para despliegues automáticos.

## Prerrequisitos

- LAB 0 a LAB 7 completados.
- Repositorio GitHub creado.
- Código del Lakehouse subido al repo.
- Terraform y Dagster funcionando localmente.

## Instalación y setup

GitHub Actions no requiere instalación local.
Solo necesitás:
`.github/workflows/`

### PASO 1 - Crear carpeta de workflows

**En la raíz del repo**

```bash
mkdir -p .github/workflows
```

### PASO 2 - Crear workflow para Terraform

**Archivo**

```text
.github/workflows/terraform.yml
```

- Este workflow valida que tu infraestructura es correcta antes de mergear.

### PASO 3 - Crear workflow para lint de Python

**Archivo**

```text
.github/workflows/python.yml
```

- Esto asegura que tu código es acorde.

### PASO 4 - Crear workflow para Dagster

**Archivo**

```text
.github/workflows/dagster.yml
```


- Esto valida que tus assets Dagster están bien definidos.

### PASO 6 - Agregar badges al README

**En tu README.md**

```markdown
![Terraform](https://github.com/<USER>/<REPO>/actions/workflows/terraform.yml/badge.svg)
![Tests](https://github.com/<USER>/<REPO>/actions/workflows/tests.yml/badge.svg)
![Dagster](https://github.com/<USER>/<REPO>/actions/workflows/dagster.yml/badge.svg)
```

### PASO 7 - Probar el pipeline

**Hacer un commit**

```bash
git add .
git commit -m "Add CI/CD workflows"
git push
```

Ir a GitHub -> Actions
Ver los pipelines ejecutándose.

- Si todo está verde, tu Lakehouse es CI/CD-ready.

## Validación

- Terraform validado automáticamente
- Tests de Python ejecutados
- Dagster validado
- Workflows funcionando en GitHub
- Badges agregados al README

## Código adicional opcional

- Cache de dependencias Python:

```yaml
- uses: actions/cache@v3
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
```

## Resultado esperado

- Al finalizar este lab, deberías tener:
- CI/CD completo para tu Lakehouse
- Validación automática de infraestructura
- Validación automática de pipelines
- Tests automatizados
- Workflows encadenados
- Base para despliegues automáticos
- Este lab convierte tu Lakehouse en un sistema profesional y enterprise-ready.
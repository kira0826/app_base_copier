# app_base_copier

Plantilla de [Copier](https://copier.readthedocs.io) que genera aplicaciones Django + DRF con SPA en React, Oracle y
login OIDC. Tiene dos modos: crear un **proyecto** completo o añadir una **entidad** (CRUD) a un proyecto ya creado.

## Qué incluye

Cada proyecto generado trae resuelto lo siguiente:

| Área              | Solución                                                                                                        |
| ----------------- | --------------------------------------------------------------------------------------------------------------- |
| Backend           | Django 6.1 + DRF sobre Oracle, servido con uvicorn; una app de Django por entidad                               |
| Seguridad         | Login OIDC (Keycloak local, WSO2 en producción), sesión en servidor, JWT, roles, CSRF y CSP                     |
| SPA               | React 19 + TypeScript + Redux Toolkit + MUI con Vite; Django sirve el resultado                                 |
| Entidades         | CRUD completo desde un YAML: API, migración, pantallas, textos y pruebas                                        |
| Salud             | [django-health-check](https://codingjoe.dev/django-health-check/) en `/management/health`                       |
| Documentación API | OpenAPI 3 y Swagger UI con [drf-spectacular](https://drf-spectacular.readthedocs.io), solo para administradores |
| Calidad           | pytest, ruff, mypy, import-linter, Vitest, Playwright, ESLint y Prettier; hooks de pre-commit                   |
| Arranque          | `copier copy` deja `.env`, dependencias y hooks de git listos en Linux, macOS y Windows                         |
| Agentes de IA     | `AGENTS.md` y el skill `base` (`.agents/skills/base/`) con los pasos de cada tarea                              |
| Higiene de git    | `.gitignore` que deja fuera secretos, cachés y archivos locales de editores y asistentes                        |
| Actualización     | `copier update` a mano une los cambios de la plantilla con los del proyecto                                     |

## Plataformas

La plantilla y los proyectos que genera funcionan igual en **Linux, macOS y Windows**, desde cualquier terminal
(bash, zsh, PowerShell o cmd). Para que así sea:

- Todos los comandos son tareas de `uv run poe` o scripts de Python. No hay scripts de shell.
- No hay enlaces simbólicos, y `.gitattributes` fija los finales de línea en LF también en Windows.
- Las tareas de Copier y los hooks de git llaman a los programas (`uv`, `pnpm`, `git`) directamente.

Requisitos en los tres sistemas: git, [uv](https://docs.astral.sh/uv/), Docker, y Node con pnpm
(`corepack enable` instala la versión que pide cada proyecto). En Docker Desktop (Windows y macOS) hay que
activar _host networking_ en la configuración: el contenedor de Keycloak lo usa.

## Estructura

```text
copier.yml            preguntas, validaciones y selección del modo (proyecto o entidad)
template/             lo que recibe cada proyecto nuevo
  .agents/skills/     skill `base` para agentes de IA (`.claude/skills/base/` remite a él)
  app/core/           base común: seguridad, errores, cuenta, Banner, SPA
  app/entities/       las entidades del proyecto, una app de Django por carpeta
  config/             settings, urls (salud, OpenAPI) y arranque ASGI
  scripts/            pasos de los comandos y del arranque, en Python para que sirvan en cualquier sistema
  frontend/           SPA: app/ (código), i18n/ (textos), content/ (estilos e imágenes)
  vite/               configuración de Vite
  docker/             Oracle y Keycloak locales
  tests/              pytest, y Playwright en tests/e2e/
entity/template/      lo que se genera por cada entidad: API, migración, pantallas, textos y pruebas
examples/             entidad de ejemplo (Estudiante)
scripts/gen.py        regenera el proyecto de prueba en ../_generated/base
tests/                pruebas de la plantilla
```

Los archivos `.jinja` se rellenan con las respuestas; el resto se copia tal cual.

## Comandos

Para trabajar en la plantilla bastan git y [uv](https://docs.astral.sh/uv/).

| En este repositorio             | Qué hace                                      |
| ------------------------------- | --------------------------------------------- |
| `uv run poe`                    | Lista los comandos                            |
| `uv run poe new <destino>`      | Crea un proyecto desde esta copia local       |
| `uv run poe gen`                | Regenera el proyecto de prueba                |
| `uv run poe gen-example`        | Lo mismo, con la entidad Estudiante           |
| `uv run poe test` / `test-fast` | Pruebas de la plantilla, con o sin las lentas |

Cada proyecto generado trae los suyos (`setup`, `dev`, `test`, `entity`, `update`...): están en su `README.md`.

### Tipos de TypeScript en el editor

`template/` no tiene `node_modules` (su `package.json` es una plantilla), y el editor marca errores como
"Cannot find type definition file for 'node'". Se arreglan enlazando las dependencias del proyecto de prueba:

```bash
uv run poe gen    # también instala las dependencias del proyecto de prueba
ln -s ../_generated/base/node_modules node_modules   # Windows (cmd): mklink /J node_modules ..\_generated\base\node_modules
```

## Crear un proyecto que se pueda actualizar

Créalo desde la URL del repositorio, no desde una carpeta local:

```bash
uvx copier@9.19.1 copy --trust git@ssh.bitbucket.org:icesi-desarrollo/generator-copier.git mi_proyecto
cd mi_proyecto
uv run poe setup
git add -A
git commit -m "chore: proyecto inicial"
```

Al terminar, `copier copy` ejecuta una tarea (`scripts/tasks.py bootstrap`) que crea `.env`, instala las
dependencias (`uv sync`, `pnpm install`), inicia el repositorio de git si no existe y activa los hooks de
pre-commit. Usa el Python de Copier y no una shell, así que es igual en los tres sistemas. Es segura:

- Si falta una herramienta (uv, Node, pnpm, git) no falla: indica qué instalar y qué comando repetir.
- No toca hooks ajenos: no los instala si el proyecto queda dentro de otro repositorio o si `core.hooksPath`
  está definido, y conserva los hooks que ya existan.
- Solo corre al crear el proyecto, nunca en `copier update`. Se omite con `copier copy --skip-tasks`.

Los contenedores, la base de datos y el build quedan para `uv run poe setup`, que necesita Docker.

`.copier-answers.yml` guarda el origen (`_src_path`) y la versión (`_commit`). No lo borres ni lo ignores en git.

## Actualizar un proyecto

Con todo guardado en un commit, dentro del proyecto:

```bash
uv run poe update                                                        # el proyecto
uv run poe update --answers-file .copier-answers.entity-estudiante.yml   # una entidad
```

La actualización se lanza a mano: no forma parte de los hooks de pre-commit ni de ninguna tarea automática.
Copier une los cambios de la plantilla con los del equipo. Si ambos cambiaron las mismas líneas, deja marcas de
conflicto para resolver a mano. Revisa `git diff`, también los archivos borrados, antes del commit.

Quien actualiza necesita acceso a `_src_path`. Si es una carpeta de otra máquina, cámbialo por la URL en todos los
`.copier-answers*.yml`, haz commit y actualiza. La versión de `_commit` debe existir en ese repositorio.

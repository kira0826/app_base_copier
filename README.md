# app_base_copier

Plantilla de [Copier](https://copier.readthedocs.io) que genera aplicaciones Django + DRF con SPA en React, Oracle y
login OIDC. Tiene dos modos: crear un **proyecto** completo o añadir una **entidad** (CRUD) a un proyecto ya creado.

## Estructura

```text
copier.yml            preguntas, validaciones y selección del modo (proyecto o entidad)
template/             lo que recibe cada proyecto nuevo
  app/core/           base común: seguridad, errores, cuenta, Banner, SPA
  app/entities/       las entidades del proyecto, una app de Django por carpeta
  config/             settings, urls y arranque ASGI
  frontend/           SPA: app/ (código), i18n/ (textos), content/ (estilos e imágenes)
  vite/               configuración de Vite
  docker/             Oracle y Keycloak locales
  tests/              pytest, y Playwright en tests/e2e/
entity/template/      lo que se genera por cada entidad: API, migración, pantallas, textos y pruebas
examples/             entidad de ejemplo (Estudiante)
scripts/gen.sh        regenera el proyecto de prueba en ../_generated/base
tests/                pruebas de la plantilla
docs/superpowers/     diseños y planes
```

Los archivos `.jinja` se rellenan con las respuestas; el resto se copia tal cual.

## Comandos

Requisitos: git y [uv](https://docs.astral.sh/uv/). Son los mismos en Linux, macOS y Windows.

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
uv run poe gen
cd ../_generated/base && ./pnpmw install && cd -
ln -s ../_generated/base/node_modules node_modules   # Windows (cmd): mklink /J node_modules ..\_generated\base\node_modules
```

## Crear un proyecto que se pueda actualizar

Créalo desde la URL del repositorio, no desde una carpeta local:

```bash
uvx copier@9.19.1 copy --trust git@github.com:kira0826/app_base_copier.git mi_proyecto
cd mi_proyecto
git init
uv run poe setup
git add -A
git commit -m "chore: proyecto inicial"
```

`.copier-answers.yml` guarda el origen (`_src_path`) y la versión (`_commit`). No lo borres ni lo ignores en git.

## Actualizar un proyecto

Con todo guardado en un commit, dentro del proyecto:

```bash
uv run poe update                                                        # el proyecto
uv run poe update --answers-file .copier-answers.entity-estudiante.yml   # una entidad
```

Copier une los cambios de la plantilla con los del equipo. Si ambos cambiaron las mismas líneas, deja marcas de
conflicto para resolver a mano. Revisa `git diff`, también los archivos borrados, antes del commit.

Quien actualiza necesita acceso a `_src_path`. Si es una carpeta de otra máquina, cámbialo por la URL en todos los
`.copier-answers*.yml`, haz commit y actualiza. La versión de `_commit` debe existir en ese repositorio.

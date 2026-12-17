# SPA sin JHipster Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** El SPA generado por la plantilla no conserva nada de JHipster ni de Java, mantiene es/en y deja Administración solo con Salud.

**Architecture:** Un test de guardia en el repo de la plantilla genera proyecto + entidad de ejemplo y busca patrones prohibidos; cada patrón es un caso `xfail(strict=True)` que la tarea dueña convierte en verde. `react-jhipster` se reemplaza por un módulo propio `app/shared/i18n` con la misma forma de uso; lo demás es borrado y renombrado.

**Tech Stack:** Copier 9.19.1, React 19 + MUI 9 + Redux Toolkit, Vite, Vitest, Playwright, Django 6.1 + DRF (solo `I18N_PREFIX` y tipos de problema).

**Spec:** `docs/superpowers/specs/2026-12-17-spa-sin-jhipster-design.md`

## Global Constraints

- Rama `feat/spa-sin-jhipster`; `main` no se toca.
- Se conservan es/en, los JSON de `frontend/i18n/{es,en}/` y el selector de idioma.
- Administración queda solo con Salud (`/management/health`).
- Se mantienen: el claim `https://www.jhipster.tech/roles` (backend), la skill `.agents/skills/jdl-to-copier`, los atributos `data-cy`, `APP_NAME` y el header `X-<APP_NAME>-alert`.
- Prefijo de claves de entidad: `entities` (antes `baseApp`).
- Tipos de problema: `urn:problem-type:problem-with-message` y `urn:problem-type:constraint-violation` (antes `https://www.jhipster.tech/problem/...`).
- Dependencias a quitar: `react-jhipster`, `generator-jhipster`, `prettier-plugin-java`, `swagger-ui-dist`. Sin dependencias nuevas. `pnpm-lock.yaml` de la plantilla se regenera con `./pnpmw install` en cada tarea que cambie `package.json.jinja`.
- Commits del repo de la plantilla terminan con `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Node en `/home/curaca/.nvm/versions/node/v24.22.2/bin`; comandos del proyecto con `./pnpmw`.

## Verificación de proyecto generado (referida como **VERIFY-GEN**)

Desde el repo de la plantilla:

```bash
scripts/gen.sh --with-example            # regenera _generated/base (proyecto Base + Estudiante)
cd /home/curaca/semillero/_generated/base
./pnpmw install && ./pnpmw exec tsc -p tsconfig.app.json --noEmit && ./pnpmw run test && ./pnpmw run lint && ./pnpmw run webapp:build
```
Expected: tsc sin errores, Vitest todo verde, eslint sin errores, build OK. (Si un script de `package.json` tiene otro nombre, usar el existente y ledgerarlo.)

## Review Focus

1. Cambiar de idioma con una página ya abierta: todos los textos `<Translate>` y `translate()` (menús incluidos) deben cambiar sin recargar.
2. Clave faltante o JSON aún sin cargar: el comportamiento debe ser el mismo de `react-jhipster` 1.1.0 con `setRenderInnerTextForMissingKeys(false)` (mismo texto de reemplazo), no una excepción ni `undefined`.
3. Interpolación con parámetros del backend (`X-<APP>-params`, mensajes de error con `{{ param }}`) y con valores numéricos o ausentes.
4. Idioma guardado en `sessionStorage` por la versión anterior (`react-jhipster` guarda JSON): un usuario que ya tenía `locale` debe seguir viendo su idioma.
5. Avisos de éxito tras crear/editar/borrar una entidad: la clave `entities.<entidad>.created|updated|deleted` debe resolverse a texto, no mostrarse cruda.

---

### Task 1: Test de guardia en la plantilla

**Files:**
- Create: `tests/test_no_jhipster.py`

**Interfaces:**
- Produces: casos parametrizados `test_generated_frontend_has_no(pattern_id)` con ids `react-jhipster`, `admin-actuator`, `java-text`, `build-leftovers`, `account-i18n`, `entity-prefix`, `problem-types`, `any-jhipster`. Cada tarea quita el `xfail` de los suyos.

- [ ] **Step 1: Escribir el test**

Fixture de módulo que genera un proyecto (`project_name="Base"`, `app_path="/app_path"`) y luego la entidad de `examples/estudiante.yml` con `copier.run_copy(..., vcs_ref="HEAD", unsafe=True, defaults=True, overwrite=True)` sobre una copia git del repo, igual que `tests/test_entity_generation.py` (`template_repo`, `project`, `_entity`). Alcance escaneado (rutas relativas al proyecto): `frontend/**`, `package.json`, `.prettierrc`, `vite/**`, `pnpmw`, `pnpmw.cmd`, `tests/e2e/**`, `eslint.config.js`, `playwright.config.ts`, `pnpm-lock.yaml`; más `app/core/errors/handler.py` y `config/project.py` solo para `entity-prefix` y `problem-types`.

Patrones (regex, `re.IGNORECASE`), con el `xfail(strict=True, reason="owned by Task N")` indicado:

| id | regex | dueño |
|---|---|---|
| `react-jhipster` | `react-jhipster` | Task 2 |
| `admin-actuator` | `management/(?!health)\|swagger\|SwaggerUI\|v3/api-docs` | Task 3 |
| `java-text` | `java hipster\|\bjava\b(?!script)\|spring` | Task 4 |
| `build-leftovers` | `mvnw\|gradle\|maven\|prettier-plugin-java\|generator-jhipster\|jhipster-needle\|\bjhi?-[a-z]` | Task 4 |
| `entity-prefix` | `baseApp\.` en frontend; `I18N_PREFIX: Final = "baseApp"` en `config/project.py` | Task 5 |
| `problem-types` | `jhipster\.tech/problem` | Task 5 |
| `any-jhipster` | `jhipster` | Task 5 |

`account-i18n` (Task 4) no es regex: falla si existe alguno de `frontend/i18n/{es,en}/{activate,password,register,reset,sessions,settings,configuration,logs,metrics}.json`.

El mensaje de fallo lista `ruta:línea: texto` de cada coincidencia (máx. 20).

- [ ] **Step 2: Ejecutar**

Run: `uv run pytest tests/test_no_jhipster.py -q`
Expected: todos `xfailed` (8). Un `XPASS` significa que el patrón no detecta nada: corregir el patrón.

- [ ] **Step 3: Commit**

```bash
git add tests/test_no_jhipster.py && git commit -m "test: guard against jhipster leftovers in the generated spa"
```

### Task 2: Módulo i18n propio en lugar de `react-jhipster`

**Files:**
- Create: `template/frontend/app/shared/i18n/index.ts`, `template/frontend/app/shared/i18n/translate.tsx`, `template/frontend/app/shared/i18n/i18n.spec.tsx`, `template/frontend/app/shared/util/storage.ts`, `template/frontend/app/shared/util/storage.spec.ts`
- Modify: los 27 archivos que importan `react-jhipster` (`grep -rl react-jhipster template entity`), `template/frontend/app/shared/reducers/locale.ts`, `template/frontend/app/config/translation.ts`, `template/frontend/app/shared/util/entity-utils.ts`, `template/package.json.jinja`, `template/pnpm-lock.yaml`, plantillas de `entity/template/frontend/**`.
- Test: `tests/test_no_jhipster.py` (quitar xfail de `react-jhipster`)

**Interfaces:**
- Produces (`app/shared/i18n`):
  - `registerTranslations(locale: string, translations: Record<string, unknown>): void` (fusiona en profundidad con lo ya registrado)
  - `hasTranslations(locale: string): boolean`
  - `setDefaultLocale(locale: string): void`, `setCurrentLocale(locale: string): void`, `getCurrentLocale(): string`
  - `getVersion(): number` y `subscribe(listener: () => void): () => void` (cambian en cada registro o cambio de idioma)
  - `translate(contentKey: string, interpolate?: Record<string, unknown>, children?: string): string`
  - `<Translate contentKey: string interpolate?: Record<string, unknown> component?: React.ElementType children?: React.ReactNode />`, que se re-renderiza vía `useSyncExternalStore(subscribe, getVersion)`
- Produces (`app/shared/util/storage.ts`): `Storage.session.get<T>(key: string, defaultValue?: T): T | undefined`, `Storage.session.set(key: string, value: unknown): void`, `Storage.session.remove(key: string): void`; valores serializados en JSON.
- Produces (`entity-utils.ts`): `export interface ISortBaseState { sort: string; order: string }` e `IPaginationBaseState extends ISortBaseState { itemsPerPage: number; activePage: number }`.
- `locale` slice: `lastChange` pasa a tomar `getVersion()`.

- [ ] **Step 1: Leer el comportamiento a igualar**

Antes de quitar la dependencia, leer en `_generated/base/node_modules/react-jhipster` la implementación de `translate`, `Translate`, la interpolación y `Storage`. Anotar en el ledger: texto devuelto para clave faltante con `renderInnerTextForMissingKeys=false`, sintaxis de interpolación, formato de `Storage` en `sessionStorage`.

- [ ] **Step 2: Escribir los tests Vitest**

`i18n.spec.tsx`:
- `translate returns the registered text for the current locale` (`global.menu.home` → "Inicio" en es, "Home" en en tras `setCurrentLocale('en')`).
- `translate interpolates params` (`'Hola {{ name }}'`, `{ name: 'Ana' }` → `'Hola Ana'`; también número `{ n: 3 }`).
- `translate keeps unknown params placeholder-free` (parámetro ausente → mismo resultado que react-jhipster, anotado en Step 1).
- `translate returns the react-jhipster fallback for a missing key` (valor anotado en Step 1).
- `registerTranslations deep-merges files of the same locale` (dos registros con ramas distintas bajo `entities` se conservan ambas).
- `Translate re-renders on locale change` (render con RTL, `act(() => setCurrentLocale('en'))`, el texto cambia sin re-render del padre).
- `Translate renders the given component` (`component="span"` → `<span>`).

`storage.spec.ts`:
- `session.get returns default when absent`; `session.set then get round-trips strings and objects`; `session.get reads a value written by react-jhipster` (valor crudo con el formato anotado en Step 1, p. ej. `'"en"'`).

- [ ] **Step 3: Ejecutar y verlos fallar**

Run (en `_generated/base`, tras copiar los specs nuevos o regenerar): `./pnpmw exec vitest run frontend/app/shared/i18n frontend/app/shared/util/storage.spec.ts`
Expected: FAIL por módulos inexistentes.

- [ ] **Step 4: Implementar los módulos y migrar imports**

Implementar las interfaces anteriores. Reemplazar cada import de `react-jhipster` (proyecto y plantillas de entidad) por `app/shared/i18n`, `app/shared/util/storage` o `app/shared/util/entity-utils`. Adaptar `locale.ts`, `translation.ts` (`setDefaultLocale('es')`, sin `setRenderInnerTextForMissingKeys`) y los specs existentes que usaban `TranslatorContext`. Quitar `react-jhipster` de `package.json.jinja` y regenerar `pnpm-lock.yaml` con `./pnpmw install` en `template/`.

- [ ] **Step 5: Verificar**

VERIFY-GEN, y `uv run pytest tests/test_no_jhipster.py -q` tras quitar el xfail de `react-jhipster`.
Expected: VERIFY-GEN verde; `react-jhipster` pasa, el resto `xfailed`.

- [ ] **Step 6: Commit**

```bash
git add -A template entity tests && git commit -m "feat(spa): own i18n module replaces react-jhipster"
```

### Task 3: Administración solo con Salud, sin cinta de entorno

**Files:**
- Delete: `template/frontend/app/modules/administration/{metrics,configuration,logs,docs}/`, `template/frontend/app/shared/DurationFormat.tsx`, `template/frontend/app/shared/reducers/application-profile.ts` (y su spec si existe), `template/frontend/i18n/{es,en}/{metrics,configuration,logs}.json`
- Modify: `administration/index.tsx`, `administration.reducer.ts` + spec, `shared/layout/menus/admin.tsx`, `shared/reducers/index.ts`, `app.tsx`, `shared/layout/header/header.tsx` (sin `ribbonEnv`/`isInProduction`), `frontend/robots.txt`, `tests/e2e/support/commands.ts`, `package.json.jinja` (fuera `swagger-ui-dist`), `pnpm-lock.yaml`, `frontend/i18n/{es,en}/global.json` (`global.menu.admin.main` = "Administración" / "Administration"; fuera `metrics`, `configuration`, `logs`, `apidocs`, `userManagement`, `tracker`, `database`)
- Test: `administration.reducer.spec.ts`, `tests/test_no_jhipster.py`

**Interfaces:**
- Consumes: `translate`, `Translate` de Task 2.
- Produces: `administration` slice con solo `getSystemHealth` y estado `{ loading, errorMessage, health }`; menú admin con un único ítem `dataCy: 'health'`.

- [ ] **Step 1: Test que falla**

En `administration.reducer.spec.ts`: `initial state only tracks health` → `expect(Object.keys(reducer(undefined, { type: '' })).sort()).toEqual(['errorMessage', 'health', 'loading'])`. Añadir `admin.spec.tsx` junto a `admin.tsx`: `admin menu lists only health` (render con store de prueba y autoridad `ROLE_ADMIN`, ítems con `data-cy` dentro del menú = `['health']`). Quitar xfail de `admin-actuator`.

- [ ] **Step 2: Verlo fallar**

Run: `./pnpmw exec vitest run frontend/app/modules/administration frontend/app/shared/layout/menus` (en `_generated/base` regenerado) y `uv run pytest tests/test_no_jhipster.py -q`
Expected: FAIL (estado con logs/metrics/configuration; menú con 4+ ítems; `admin-actuator` falla con las rutas listadas).

- [ ] **Step 3: Borrar y ajustar**

Según **Files**. La ruta `/admin/health` y su modal se conservan.

- [ ] **Step 4: Verificar**

VERIFY-GEN y `uv run pytest tests/test_no_jhipster.py -q`.
Expected: verde; `react-jhipster` y `admin-actuator` pasan.

- [ ] **Step 5: Commit**

```bash
git add -A template tests && git commit -m "feat(spa): administration keeps only health, drop profile ribbon"
```

### Task 4: Textos, nombres y restos de build

**Files:**
- Modify: `template/frontend/i18n/{es,en}/home.json` y `global.json` (fuera las claves `jhipster-needle-*` y cualquier "JHipster"), `template/frontend/app/modules/home/home.tsx` + `home.spec.tsx`, `template/frontend/index.html`, `template/frontend/app/app.scss`, `template/frontend/app/config/dayjs.ts`, `template/frontend/app/shared/reducers/index.ts`, `template/frontend/app/shared/layout/header/header.tsx`, `template/eslint.config.js`, `template/vite/environment.ts.jinja`, `template/pnpmw`, `template/pnpmw.cmd`, `template/.prettierrc`, `template/package.json.jinja`, `template/pnpm-lock.yaml`, `template/frontend/app/shared/util/url-utils.ts` (comentario de Spring Security), `entity/template/frontend/**` (IDs `jh-create-entity` → `create-entity`, `jhi-confirm-delete-` → `confirm-delete-`, y los E2E/locators que los usen)
- Move: `template/frontend/app/shared/jhipster/` → `template/frontend/app/shared/http/` (actualizar imports)
- Delete: `template/frontend/i18n/{es,en}/{activate,password,register,reset,sessions,settings}.json`
- Test: `home.spec.tsx`, `tests/test_no_jhipster.py`

**Interfaces:**
- Produces: claves `home.title` = "Bienvenido a {{ name }}" / "Welcome to {{ name }}", `home.subtitle` = "Esta es su página de inicio" / "This is your home page", `home.logged.message` sin cambios; `home.tsx` pasa `name` desde el título de la app (`document.title` no: usar la constante existente del nombre del proyecto si la hay en `app/config/constants.ts`; si no existe, añadir `APP_TITLE = '{{ project_name }}'` vía `constants.ts.jinja`). Sin enlaces externos.

- [ ] **Step 1: Test que falla**

`home.spec.tsx`: `home greets with the project name` (render sin sesión → texto contiene "Bienvenido a Base" con traducciones es registradas desde el JSON real) y `home has no external links` (`container.querySelectorAll('a[href^="http"]').length === 0`). Quitar xfail de `java-text`, `build-leftovers`, `account-i18n`.

- [ ] **Step 2: Verlo fallar**

Run: Vitest de `frontend/app/modules/home` en `_generated/base` regenerado y `uv run pytest tests/test_no_jhipster.py -q`
Expected: FAIL en los dos tests de home y en los tres casos del guardia.

- [ ] **Step 3: Aplicar los cambios**

Según **Files**. `pnpmw`/`pnpmw.cmd`: borrar la rama `mvnw` y dejar solo la instalación de Node/pnpm existente. `.prettierrc`: `plugins: ["prettier-plugin-packagejson"]`, sin override `*.java`. Quitar `generator-jhipster` y `prettier-plugin-java` de `package.json.jinja`; regenerar `pnpm-lock.yaml`.

- [ ] **Step 4: Verificar**

VERIFY-GEN, `./pnpmw exec prettier --check .` en `_generated/base`, y `uv run pytest tests/test_no_jhipster.py -q`.
Expected: verde; solo `entity-prefix`, `problem-types` y `any-jhipster` siguen `xfailed`.

- [ ] **Step 5: Commit**

```bash
git add -A template entity tests && git commit -m "feat(spa): neutral home and menu, drop java build leftovers"
```

### Task 5: Prefijo `entities` y tipos de problema propios

**Files:**
- Modify: `template/config/project.py.jinja` (`I18N_PREFIX: Final = "entities"`), `template/app/core/errors/handler.py` (`PROBLEM_BASE_URL = "urn:problem-type"`, tipos `f"{PROBLEM_BASE_URL}:problem-with-message"` y `:constraint-violation`), `template/tests/test_errors.py`, `template/frontend/app/shared/http/problem-details.ts`, `template/frontend/app/config/notification-middleware.ts` + spec, `entity/template/frontend/**` (claves `baseApp.` → `entities.`), `entity/template/frontend/i18n/{es,en}/{{ entity_camel }}.json.jinja` (raíz `entities`), `template/.agents/skills/jdl-to-copier/**` y `AGENTS.md.jinja` si mencionan `baseApp`
- Test: `template/tests/test_errors.py`, `notification-middleware.spec.ts`, `tests/test_no_jhipster.py`

**Interfaces:**
- Consumes: `translate` de Task 2.
- Produces: alertas `X-<APP_NAME>-alert: entities.<entidad>.<acción>`; problem `type` = `urn:problem-type:problem-with-message` | `urn:problem-type:constraint-violation`; `ProblemWithMessageType` en el SPA = `'urn:problem-type:problem-with-message'`.

- [ ] **Step 1: Tests que fallan**

`template/tests/test_errors.py`: `PROBLEM = "urn:problem-type"` y aserciones `body["type"] == f"{PROBLEM}:constraint-violation"` / `:problem-with-message`; el literal de la línea 90 pasa a `f"{I18N_PREFIX}.estudiante.updated"` si no lo es y se añade `assert I18N_PREFIX == "entities"`. `notification-middleware.spec.ts`: tipos `urn:problem-type:...`, y caso nuevo `field error label uses the entities prefix` (registrar `entities.estudiante.nombre` = "Nombre", fieldError `{objectName:'estudiante', field:'nombre'}` → el mensaje contiene "Nombre"). Quitar xfail de `entity-prefix`, `problem-types` y `any-jhipster`.

- [ ] **Step 2: Verlos fallar**

Run: `uv run pytest tests/test_errors.py -q` en `_generated/base` regenerado, Vitest del middleware, `uv run pytest tests/test_no_jhipster.py -q` en la plantilla.
Expected: FAIL por tipos y prefijo antiguos.

- [ ] **Step 3: Implementar**

Según **Files**. El claim `https://www.jhipster.tech/roles` de `app/core/security/jwt.py` no se toca (está fuera del alcance escaneado).

- [ ] **Step 4: Verificar**

VERIFY-GEN; en `_generated/base`: `uv run pytest -q` (Oracle y Keycloak de la plantilla arriba en 1522/9081) y `uv run pre-commit run --all-files`; en la plantilla: `uv run pytest -q`.
Expected: todo verde; `tests/test_no_jhipster.py` sin `xfail`.

- [ ] **Step 5: Commit**

```bash
git add -A template entity tests && git commit -m "feat: entities i18n prefix and urn problem types"
```

### Task 6: Verificación integral y actualización de un proyecto existente

**Files:** ninguno nuevo salvo correcciones que salgan de la verificación (cada una con su test y ledger).

- [ ] **Step 1: E2E**

En `_generated/base`: `./pnpmw run webapp:build`, levantar `uv run uvicorn config.asgi:application --port 8080` en segundo plano, `./pnpmw run e2e`, detener el uvicorn por su PID.
Expected: todos los E2E verdes (incluida la entidad Estudiante con los valores guardados).

- [ ] **Step 2: Comprobación en navegador**

Login admin/admin, cambiar es↔en en el inicio y en Estudiante, abrir Administración → Salud, crear/editar/borrar un Estudiante y leer los avisos.
Expected: textos sin "JHipster"/"Java", cambio de idioma inmediato, avisos legibles (no claves crudas), solo "Salud" en Administración, sin errores de consola por `management/info`.

- [ ] **Step 3: `copier update` sobre un proyecto generado desde `main`**

Generar un proyecto desde `main` (clon temporal de la plantilla en `main`) con la entidad de ejemplo, commit, y luego `uvx copier@9.19.1 update --trust --defaults --vcs-ref feat/spa-sin-jhipster` y el update de la entidad con su `--answers-file`. Resolver conflictos si los hay y anotarlos.
Expected: el proyecto actualizado pasa tsc, Vitest, build y no contiene los patrones del guardia; si un archivo borrado en la plantilla queda en el proyecto, anotarlo como hallazgo para la respuesta final.

- [ ] **Step 4: Commit de correcciones (si las hubo)**

```bash
git add -A && git commit -m "fix(spa): <hallazgo>"
```

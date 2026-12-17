# Plantilla Copier Django — Entregable 1: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir el primer entregable usable: una plantilla Copier que genera un monolito Django + DRF **fullstack con Banner**, con login OIDC (BFF) contra Keycloak local funcionando, JWT, roles desde BD, y **una entidad generada** por la subplantilla, validable hito por hito.

**Architecture:** Repositorio `app_base_copier` con dos plantillas Copier: la del proyecto (`copier.yml` en la raíz, `_subdirectory: template`) y la de entidad (`entity/copier.yml`, `_subdirectory: template`). El proyecto generado es un Django 6.1 con el código transversal en `app/core/` y las entidades como apps Django autodescubiertas en `app/entities/`. La SPA de `app_base_jh` se copia en `frontend/` y Django la sirve con WhiteNoise bajo `APP_PATH`.

**Tech Stack:** Python 3.14, Django 6.1.4, DRF 3.18.3, Authlib 1.9.12 (cliente OIDC), joserfc 1.8.0 (JWT), oracledb 26.2.0 (thin), cryptography 51.0.1 (Fernet), whitenoise 6.12.0, uvicorn 0.58.0, requests 2.34.2; pruebas pytest 9.2.0, pytest-django 4.14.0, responses 0.26.3; calidad ruff 0.17.7, mypy 2.5.0, django-stubs 6.1.3, djangorestframework-stubs 3.18.2, import-linter 2.18; Copier 9.19.1; uv; frontend con `./pnpmw` (igual que `app_base_jh`).

**Spec:** `docs/superpowers/specs/2026-12-17-plantilla-copier-django-design.md`

**Alcance de este plan:** perfil fullstack, `usa_banner = sí`, login/sesión/refresh/logout, JWT, roles, `/api/account`, errores problem+json, cabeceras, SPA servida y E2E de muestra, autodescubrimiento y una subplantilla de entidad con alcance mínimo. **Planes siguientes:** (2) perfil backend, `usa_banner = no`, `/management/*` completo, OpenAPI, logging de entrada/salida con redacción de PII y filtro CRLF, i18n del backend, enriquecimiento `userinfo`, SEC-05; (3) generador completo (relaciones, filtros, `banner`, `BannerRef`, infinite-scroll) y skill `jdl-to-copier`; (4) fase WSO2 y paso a Django 6.2.

## Cómo se ejecuta y se valida

El plan está dividido en **7 hitos**. Cada hito termina en una sección **Validación del usuario** con comandos que el usuario corre para ver esa parte funcionando. **El ejecutor se detiene al final de cada hito** y espera la confirmación del usuario antes de seguir.

Ciclo de trabajo del ejecutor:
- Editar en `template/` (o `entity/template/`).
- Regenerar el proyecto de prueba: `scripts/gen.sh` (Task 1) → `../_generated/base`.
- Correr las pruebas dentro del proyecto generado.

## Skill `jdl-to-copier` (construida antes de este plan)

Ya existe en `template/.agents/skills/jdl-to-copier/` (expuesta en este repo por `.claude/skills/jdl-to-copier`). Fija el **contrato del YAML de entidad**: `references/entity-yaml.schema.json` (`schema_version: 1`, nombres en camelCase como en JDL). La subplantilla de entidad (Task 12) implementa ese esquema, y el ejemplo de Task 13 se produce con la skill a partir de un JDL. Si una tarea necesita cambiar el esquema, se cambia en la skill (esquema, script, referencias y sus pruebas) en el mismo commit.

## Global Constraints

- **Referencia:** `app_base_jh` se lee **solo desde `main`** (`git -C /home/curaca/semillero/app_base_jh show main:<ruta>` o `git archive main`), nunca desde su directorio de trabajo. No se cambia de rama en ese repositorio. Commit de referencia: `7c3c360`.
- El paquete Python generado se llama siempre `app`; la configuración, `config`. Jinja solo en: `config/project.py.jinja`, `pyproject.toml.jinja`, `package.json.jinja`, `vite/environment.ts.jinja`, `docker/*.yml.jinja`, `README.md.jinja`, `.copier-answers.yml.jinja`.
- Python 3.14 (`requires-python = ">=3.14,<3.15"`). Versiones exactas en `pyproject.toml` (`==`).
- Oracle local: `localhost:1521/FREEPDB1`, usuario `system`, clave `oracle` **solo en `DJANGO_ENV=dev`**. Fuera de `dev`, faltar `DB_PASSWORD`, `OIDC_CLIENT_SECRET`, `DJANGO_SECRET_KEY` o `TOKEN_ENCRYPTION_KEY` hace fallar el arranque con `ImproperlyConfigured` (SEC-04).
- Keycloak local: `http://localhost:9080/realms/jhipster`, cliente `web_app`, usuarios `admin`/`admin` y `user`/`user`. Realm copiado sin cambios de `src/main/docker/realm-config/jhipster-realm.json`.
- Tablas `APP_USER`, `APP_ROLE`, `APP_USER_ROLE`, `SPBPERS`, `SPRIDEN`, `GORIROL`, `GTVSQRU`, `ZSRFOTOS`: modelos con `managed = False`. Nunca aparecen en migraciones.
- Proyecto para filtrar roles: `APP_PATH.replace("/", "").upper()` (para `/app_path` → `APP_PATH`); un rol con `PROJECT = '*'` aplica a todos.
- Caché de autoridades: 300 s, 2000 entradas. Idioma por defecto `es`.
- Autoridades heredadas (spec §6.4): sesión = solo BD; JWT en permisos DRF = claims + BD; `has_current_user_any_of_authorities` con JWT = solo claims. Claims de roles: `groups`, si no `roles`, si no `https://www.jhipster.tech/roles`; solo valores que empiezan por `ROLE_`.
- Audiencias JWT permitidas: `account`, `api://default`.
- Rutas OIDC: `{APP_PATH}/oauth2/authorization/oidc` y `{APP_PATH}/login/oauth2/code/oidc`. PKCE S256 activado (`OIDC_USE_PKCE`, por defecto `True`).
- CSRF: cookie `XSRF-TOKEN` (no `HttpOnly`), cabecera `X-XSRF-TOKEN`, cookies con `path = APP_PATH`.
- CSP exacta: `default-src 'self'; frame-src 'self' data:; script-src 'self' https://storage.googleapis.com 'sha256-HPHceKxd1J5EoIoB242BVt+M8kF9qW+aTQJsa9Bwcr8='; style-src 'self' https://fonts.googleapis.com 'unsafe-inline'; img-src 'self' data:; font-src 'self' https://fonts.gstatic.com data:`
- `Permissions-Policy` exacta: `camera=(), fullscreen=(self), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), midi=(), payment=(), sync-xhr=()`; `Referrer-Policy: strict-origin-when-cross-origin`; `X-Frame-Options: SAMEORIGIN`.
- Nombre de app para alertas: `APP_NAME = f"{camel(project_slug)}App"` (slug `base` → `baseApp`); cabeceras `X-{APP_NAME}-alert`, `X-{APP_NAME}-params`.
- Commits: una línea, estilo convencional (`feat(core): ...`), terminados con la línea de atribución que pida el entorno.

## Review Focus

1. **Ruta `/api/*` nueva sin permiso explícito.** Debe responder 401 sin sesión. Prueba guardián en Task 6 que recorre todas las URLs bajo `api/` y exige 401, salvo la lista pública `["api/authenticate", "api/auth-info"]`.
2. **Sesión con tokens corruptos o cifrados con otra clave** (cambió `TOKEN_ENCRYPTION_KEY`). Se trata como sin sesión (401 en `/api`), no como 500. Prueba en Task 4.
3. **Usuario autenticado en Keycloak que no existe en `APP_USER` ni en Banner.** `/api/account` responde 200 con `authorities == ["ROLE_USER"]`, `code` y `fullName` vacíos y `photo` null. Prueba en Task 6.
4. **`Origin` ausente o fuera de la lista blanca en el logout.** `post_logout_redirect_uri` usa `SITE_URL + APP_PATH`, nunca el `Origin` recibido. Prueba en Task 7.
5. **Ruta de la SPA con punto o bajo `/api`.** No se reescribe a `index.html`: `/api/x` da 401 y `/favicon.ico` sale de estáticos o da 404. Prueba en Task 10.

---

# Hito 1 — Esqueleto generable

### Task 1: Plantilla mínima que genera un Django que arranca

**Files:**
- Create: `copier.yml`, `scripts/gen.sh`, `tests/test_generation.py`, `pyproject.toml` (repositorio de la plantilla: dependencias de desarrollo `copier==9.19.1`, `pytest==9.2.0`, `jsonschema`, `pyyaml`; `testpaths` incluye `template/.agents/skills/jdl-to-copier/tests`)
- Create: `template/.claude/skills` → symlink a `../.agents/skills` (como en `app_base_jh`); `copier.yml` con `_preserve_symlinks: true`
- Create: `template/pyproject.toml.jinja`, `template/.python-version`, `template/manage.py`, `template/config/{__init__,settings,urls,asgi,wsgi}.py`, `template/config/project.py.jinja`, `template/app/__init__.py`, `template/app/core/{__init__,apps}.py`, `template/app/core/management/{__init__,views,urls}.py`, `template/app/entities/__init__.py`, `template/tests/{__init__,conftest}.py`, `template/tests/test_health.py`, `template/.copier-answers.yml.jinja`, `template/.gitignore`

**Interfaces:**
- Produces:
  - `config.project`: `PROJECT_NAME: str`, `PROJECT_SLUG: str`, `APP_PATH: str` (con `/` inicial, sin `/` final), `APP_NAME: str`, `SERVER_PORT: int`, `PROFILE: Literal["fullstack","backend"]`, `USA_BANNER: bool`.
  - Todas las URLs del proyecto se montan bajo `APP_PATH` en `config/urls.py`. Las apps agregan `urls.py` incluidos desde ahí.
  - `scripts/gen.sh [OUT]`: genera con `copier copy --trust --defaults --overwrite --data project_name=Base --data app_path=/app_path . "${OUT:-../_generated/base}"`.
- Preguntas de `copier.yml`: `project_name` (str), `project_slug` (por defecto: `project_name` en minúsculas con `_`), `app_path` (por defecto `/{{ project_slug }}`, validador: empieza por `/` y no termina en `/`), `profile` (`fullstack`|`backend`, por defecto `fullstack`), `usa_banner` (bool, `true`), `server_port` (int, 8080). `_subdirectory: template`, `_templates_suffix: .jinja`.

- [ ] **Step 1: Escribir las pruebas de generación que fallan** (`tests/test_generation.py`; usan `copier.run_copy` hacia `tmp_path`)
  - `test_default_generation_creates_django_project`: existen `manage.py`, `config/project.py` y `.copier-answers.yml`. `config/project.py` contiene `APP_PATH = "/app_path"` y `APP_NAME = "baseApp"`.
  - `test_skill_is_shipped`: existen `.agents/skills/jdl-to-copier/SKILL.md` y el symlink `.claude/skills` → `../.agents/skills`.
  - `test_app_path_validator_rejects_trailing_slash`: `app_path="/x/"` lanza el error de validación de Copier.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_generation.py -v` → FAIL (no hay `copier.yml`).
- [ ] **Step 3: Crear `copier.yml` y el esqueleto de `template/`.** Settings: `DJANGO_ENV` (por defecto `dev`), `USE_TZ = True`, `TIME_ZONE = "UTC"`, `LANGUAGE_CODE = "es"`. `INSTALLED_APPS` con `django.contrib.contenttypes`, `django.contrib.sessions`, `rest_framework` y `app.core`, **sin** `django.contrib.auth` ni admin. `config/urls.py` monta `path(APP_PATH.lstrip("/") + "/", include(...))`.
- [ ] **Step 4: Escribir la prueba del proyecto generado** (`template/tests/test_health.py`). `test_health_is_public_and_up`: `GET {APP_PATH}/management/health` sin sesión → 200, `application/json`, `body["status"] == "UP"`.
- [ ] **Step 5: Implementar `health(request) -> JsonResponse` en `app/core/management/views.py`** (sin BD todavía).
- [ ] **Step 6: Verificar.** `uv run pytest tests -v` en la plantilla, y `scripts/gen.sh && cd ../_generated/base && uv sync && uv run pytest tests/test_health.py -v` → PASS. `uv run ruff check . && uv run mypy app config` sin errores.
- [ ] **Step 7: Commit.** `feat(template): scaffold copier template generating a bootable django project`

### Task 2: Infraestructura local (Oracle + Keycloak) y settings seguros

**Files:**
- Create: `template/docker/oracle.yml.jinja`, `template/docker/keycloak.yml.jinja` (copiados de `main:src/main/docker/{oracle,keycloak}.yml`; `name: {{ project_slug }}`; rutas relativas a `docker/`), `template/docker/oracle-init/01_init_data.sql` y `template/docker/realm-config/jhipster-realm.json` (copiados sin cambios de `main`), `template/.env.example`, `template/config/env.py`
- Modify: `template/config/settings.py`, `template/app/core/management/views.py`
- Test: `template/tests/test_settings.py`, `template/tests/test_health.py`

**Interfaces:**
- Produces: `config.env.require(name: str, dev_default: str | None = None) -> str`. Si la variable falta, devuelve `dev_default` solo cuando `DJANGO_ENV == "dev"`; en otro caso lanza `ImproperlyConfigured(name)`.
- Variables: `DB_HOST`, `DB_PORT`, `DB_SERVICE`, `DB_USERNAME`, `DB_PASSWORD`, `DJANGO_SECRET_KEY`, `OIDC_ISSUER_URI` (dev: `http://localhost:9080/realms/jhipster`), `OIDC_CLIENT_ID` (dev: `web_app`), `OIDC_CLIENT_SECRET`, `TOKEN_ENCRYPTION_KEY`, `SITE_URL` (dev: `http://localhost:{SERVER_PORT}`), `ALLOWED_ORIGINS` (dev: `http://localhost:{SERVER_PORT},http://localhost:9000`).
- `DATABASES["default"]`: `ENGINE: django.db.backends.oracle`, `NAME: f"{DB_HOST}:{DB_PORT}/{DB_SERVICE}"`.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_require_uses_dev_default_in_dev`: con `DJANGO_ENV=dev`, `require("DB_PASSWORD", "oracle") == "oracle"`.
  - `test_require_fails_outside_dev`: con `DJANGO_ENV=prod` y la variable ausente lanza `ImproperlyConfigured`.
  - `test_health_reports_db_up` (`@pytest.mark.django_db`): `body["components"]["db"]["status"] == "UP"`.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_settings.py tests/test_health.py -v` → FAIL.
- [ ] **Step 3: Implementar `config/env.py`, usarlo en settings y agregar el chequeo de BD (`SELECT 1 FROM DUAL`) a `health`.** Configuración de prueba de Oracle: `DATABASES["default"]["TEST"] = {"USER": "test_app", "PASSWORD": "test_app", "TBLSPACE": "test_app", "TBLSPACE_TMP": "test_app_tmp"}`.
- [ ] **Step 4: Verificar.** `docker compose -f docker/oracle.yml up --wait && uv run pytest tests -v` → PASS.
- [ ] **Step 5: Commit.** `feat(infra): add local oracle and keycloak compose with fail-closed settings`

**Validación del usuario (Hito 1):**
```bash
cd /home/curaca/semillero/app_base_copier && scripts/gen.sh
cd ../_generated/base && uv sync
docker compose -f docker/oracle.yml up --wait
docker compose -f docker/keycloak.yml up --wait
uv run uvicorn config.asgi:application --port 8080
curl -s http://localhost:8080/app_path/management/health   # {"status":"UP","components":{"db":{"status":"UP"}}}
```

---

# Hito 2 — Roles y Banner

### Task 3: Modelos no gestionados y resolución de autoridades

**Files:**
- Create: `template/app/core/security/{__init__,models,authorities,constants}.py`, `template/app/core/banner/{__init__,models,services}.py`, `template/app/core/text.py`
- Test: `template/tests/test_authorities.py`, `template/tests/test_banner.py`, `template/tests/test_text.py`

**Interfaces:**
- Consumes: `config.project.APP_PATH`.
- Produces:
  - `app.core.security.constants`: `ADMIN = "ROLE_ADMIN"`, `USER = "ROLE_USER"`, `ANONYMOUS = "ROLE_ANONYMOUS"`.
  - `app.core.security.models`: `UserRecord` (`APP_USER`: `id_user` pk, `username`), `Role` (`APP_ROLE`: `id_role` pk, `authority`, `project`), `UserRole` (`APP_USER_ROLE`, `CompositePrimaryKey("id_user","id_role")`). Todos `managed = False`.
  - `app.core.security.authorities.get_authorities_by_username(username: str) -> frozenset[str]`: `{ROLE_USER}` ∪ roles de `app_user_role` cuyo `upper(project) == project_code()` o `project == '*'` ∪ audiencias de `GORIROL` del PIDM cuyo `SPBPERS_SSN == username`. Caché de Django (`locmem`, alias `"authorities"`, `TIMEOUT=300`, `MAX_ENTRIES=2000`).
  - `app.core.security.authorities.project_code() -> str`.
  - `app.core.banner.models`: `Person` (`SPBPERS`: `pidm` pk, `id_card` = `SPBPERS_SSN`, `legal_name`), `Spriden` (`SPRIDEN`: `pidm` pk, `change_ind`, `code` = `SPRIDEN_ID`, `first_name`, `middle_name`, `last_name`; manager por defecto con `change_ind__isnull=True`), `Audience` (`GORIROL`: `CompositePrimaryKey("pidm","role_group","role")`), `Photo` (`ZSRFOTOS`: `CompositePrimaryKey("nombre","consecutivo")`, `activa`, `foto` BinaryField; manager por defecto con `activa="A"`). Todos `managed = False`.
  - `app.core.banner.services`: `find_code_by_id_card(id_card: str) -> str | None`, `find_full_name_by_id_card(id_card: str) -> str | None`, `find_photo_by_id_card(id_card: str, max_bytes: int = 5_000_000) -> bytes | None` (foto activa de mayor `CONSECUTIVO` para `NOMBRE = code`; `None` si supera `max_bytes`, por SEC-12).
  - `app.core.text.normalize_name(legal_name: str | None) -> str`: recorta, colapsa espacios, minúsculas y primera letra de cada palabra en mayúscula; `""` si es nulo o vacío.

- [ ] **Step 1: Escribir las pruebas que fallan** (BD real con la semilla de `01_init_data.sql`)
  - `test_admin_has_user_and_admin_roles`: `get_authorities_by_username("admin") == {"ROLE_USER","ROLE_ADMIN"}`.
  - `test_student_gets_banner_audience`: `get_authorities_by_username("estudiante_pre") == {"ROLE_USER","ESTUDIANTE_PRE"}`.
  - `test_unknown_user_gets_only_role_user`: `get_authorities_by_username("nadie") == {"ROLE_USER"}`.
  - `test_project_code_from_app_path`: con `APP_PATH="/app_path"`, `project_code() == "APP_PATH"`.
  - `test_code_and_name_for_admin`: `find_code_by_id_card("admin") == "A00000001"`, `find_full_name_by_id_card("admin") == "Administrador"`.
  - `test_normalize_name`: `normalize_name("  JUAN   pérez ") == "Juan Pérez"`, `normalize_name(None) == ""`.
  - `test_banner_tables_never_migrated`: `makemigrations --check --dry-run` no menciona `SPRIDEN`, `GORIROL` ni `APP_USER`.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_authorities.py tests/test_banner.py tests/test_text.py -v` → FAIL.
- [ ] **Step 3: Implementar los modelos y las funciones** según las firmas. Las consultas usan el ORM (sin SQL crudo), en una sola consulta para roles y otra para audiencias.
- [ ] **Step 4: Verificar.** Mismo comando → PASS.
- [ ] **Step 5: Commit.** `feat(core): resolve authorities from app roles and banner audiences`

**Validación del usuario (Hito 2):**
```bash
uv run pytest tests/test_authorities.py tests/test_banner.py -v
uv run python manage.py shell -c "from app.core.security.authorities import get_authorities_by_username as g; print(g('admin'), g('estudiante_pre'))"
```

---

# Hito 3 — Login BFF con Keycloak

### Task 4: Tokens cifrados en la sesión

**Files:**
- Create: `template/app/core/security/tokens.py`
- Test: `template/tests/test_tokens.py`

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) TokenSet(access_token: str, refresh_token: str | None, id_token: str | None, expires_at: int)`.
  - `store_tokens(session: SessionBase, tokens: TokenSet) -> None` guarda en `session["oidc_tokens"]` un string Fernet (clave: `TOKEN_ENCRYPTION_KEY`).
  - `load_tokens(session: SessionBase) -> TokenSet | None` devuelve `None` si falta o no se puede descifrar.
  - `is_expired(tokens: TokenSet, now: int, skew: int = 60) -> bool`.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_roundtrip`: `load_tokens(s) == t` después de `store_tokens(s, t)`.
  - `test_session_value_does_not_contain_raw_token`: `"secret-access" not in s["oidc_tokens"]`.
  - `test_tampered_or_other_key_returns_none`: con el valor alterado o una clave distinta, `load_tokens(s) is None` (Review Focus 2).
  - `test_is_expired_with_skew`: `is_expired(TokenSet(..., expires_at=1000), now=941) is True` y `now=939` → `False`.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_tokens.py -v` → FAIL.
- [ ] **Step 3: Implementar** con `cryptography.fernet.Fernet`.
- [ ] **Step 4: Verificar.** → PASS.
- [ ] **Step 5: Commit.** `feat(security): store oidc tokens encrypted in the server session`

### Task 5: Login OIDC (Authorization Code + PKCE) con Authlib

**Files:**
- Create: `template/app/core/security/oidc.py`, `template/app/core/security/principal.py`, `template/app/core/security/urls.py`
- Modify: `template/config/settings.py` (sesión: `SESSION_ENGINE="django.contrib.sessions.backends.db"`, `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SECURE = DJANGO_ENV != "dev"`, `SESSION_COOKIE_SAMESITE="Lax"`, `SESSION_COOKIE_AGE=1800`, `SESSION_SAVE_EVERY_REQUEST=True`, `SESSION_COOKIE_PATH=APP_PATH`)
- Test: `template/tests/test_oidc_login.py`

**Interfaces:**
- Consumes: `get_authorities_by_username`, `store_tokens`, `TokenSet`.
- Produces:
  - `@dataclass(frozen=True) AppPrincipal(login: str, authorities: frozenset[str], claim_authorities: frozenset[str], attributes: Mapping[str, Any], via: Literal["session","jwt"])` con `is_authenticated = True` (propiedad).
  - `app.core.security.oidc.oauth`: registro Authlib `oidc` con `server_metadata_url = f"{OIDC_ISSUER_URI}/.well-known/openid-configuration"`, `client_kwargs={"scope": "openid", "code_challenge_method": "S256"}` (sin `code_challenge_method` si `OIDC_USE_PKCE=False`).
  - Vistas: `authorize(request)` en `oauth2/authorization/oidc` (redirige al IdP con `redirect_uri = SITE_URL + APP_PATH + "/login/oauth2/code/oidc"`) y `callback(request)` en `login/oauth2/code/oidc`.
  - `complete_login(request: HttpRequest, token: Mapping[str, Any]) -> AppPrincipal`: `request.session.cycle_key()`; `login = userinfo["sub"]`; `authorities = get_authorities_by_username(login)` (solo BD); guarda `session["principal"] = {"login", "authorities", "attributes"}` y los tokens. `callback` redirige a `{APP_PATH}/`.
  - `principal_from_session(session: SessionBase) -> AppPrincipal | None`.

- [ ] **Step 1: Escribir las pruebas que fallan** (metadata del IdP simulada con `responses`)
  - `test_authorize_redirects_with_pkce`: `GET {APP_PATH}/oauth2/authorization/oidc` → 302 a `.../protocol/openid-connect/auth`, con query `client_id=web_app`, `code_challenge_method=S256`, `code_challenge` presente y `redirect_uri` terminado en `/app_path/login/oauth2/code/oidc`.
  - `test_authorize_without_pkce_when_disabled`: con `OIDC_USE_PKCE=False`, no aparece `code_challenge`.
  - `test_complete_login_uses_db_authorities_only`: un token con `userinfo={"sub":"admin","roles":["ROLE_EXTRA"]}` produce `authorities == {"ROLE_USER","ROLE_ADMIN"}`. La clave de sesión cambia (`cycle_key`).
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Implementar** `oidc.py` y `principal.py`.
- [ ] **Step 4: Verificar.** → PASS.
- [ ] **Step 5: Commit.** `feat(security): oidc authorization code login with pkce via authlib`

### Task 6: Autenticación DRF, CSRF, cabeceras y endpoints de cuenta

**Files:**
- Create: `template/app/core/security/{middleware,drf,utils}.py`, `template/app/core/account/{__init__,views,urls}.py`
- Modify: `template/config/settings.py` (CSRF: `CSRF_COOKIE_NAME="XSRF-TOKEN"`, `CSRF_HEADER_NAME="HTTP_X_XSRF_TOKEN"`, `CSRF_COOKIE_HTTPONLY=False`, `CSRF_COOKIE_PATH=APP_PATH`, `CSRF_TRUSTED_ORIGINS=ALLOWED_ORIGINS`; `REST_FRAMEWORK` con `DEFAULT_AUTHENTICATION_CLASSES=[BearerJwtAuthentication, OidcSessionAuthentication]` y `DEFAULT_PERMISSION_CLASSES=[IsAuthenticatedPrincipal]`, `UNAUTHENTICATED_USER=None`)
- Create test util: `template/tests/support.py`
- Test: `template/tests/test_account.py`, `template/tests/test_security_rules.py`

**Interfaces:**
- Consumes: `principal_from_session`, `AppPrincipal`, `get_authorities_by_username`, servicios Banner, `normalize_name`.
- Produces:
  - `SecurityHeadersMiddleware`: agrega CSP, `Referrer-Policy` y `Permissions-Policy` exactas de Global Constraints. `X-Frame-Options` vía `XFrameOptionsMiddleware` con `SAMEORIGIN`.
  - `OidcSessionAuthentication(BaseAuthentication)`: toma `principal_from_session(request.session)`, aplica CSRF igual que `rest_framework.authentication.SessionAuthentication.enforce_csrf` y devuelve `authenticate_header = 'Bearer realm="api"'` para que DRF responda 401.
  - `BearerJwtAuthentication`: stub que devuelve `None` (se implementa en Task 9).
  - `IsAuthenticatedPrincipal`, `HasAnyAuthority(*authorities)` (fábrica de permission class). Consideran `request.user.authorities`.
  - `app.core.security.utils.has_current_user_any_of_authorities(request, *authorities: str) -> bool`: usa `claim_authorities` si `via == "jwt"`, si no `authorities`.
  - Endpoints: `GET {APP_PATH}/api/account`, `GET {APP_PATH}/api/authenticate` (`AllowAny`: 204 con principal, 401 sin), `GET {APP_PATH}/api/auth-info` (`AllowAny`: `{"issuer": OIDC_ISSUER_URI, "clientId": OIDC_CLIENT_ID}`).
  - Forma de `/api/account`: `{"login", "code", "fullName", "photo" (base64 o null), "authorities" (lista ordenada), "activated": true, "langKey"}`. `langKey` sale de `attributes["langKey"]`, o `"es"`.
  - `tests/support.py`: `login_session(client, username: str, attributes: dict | None = None) -> None` arma la sesión como lo haría `complete_login`, sin IdP.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_account_for_admin_session`: `login_session(client,"admin")`; `GET /api/account` → 200; `login=="admin"`, `code=="A00000001"`, `fullName=="Administrador"`, `authorities==["ROLE_ADMIN","ROLE_USER"]`, `activated is True`, `langKey=="es"`.
  - `test_account_for_unknown_user` (Review Focus 3): usuario `"nadie"` → 200, `authorities==["ROLE_USER"]`, `code in ("", None)`, `photo is None`.
  - `test_account_requires_authentication`: sin sesión → 401.
  - `test_authenticate_endpoint`: sin sesión 401; con sesión 204.
  - `test_auth_info`: `{"issuer": "http://localhost:9080/realms/jhipster", "clientId": "web_app"}`.
  - `test_post_without_csrf_is_rejected`: con sesión, `POST /api/test/echo` (vista DRF solo de pruebas en `template/tests/csrf_views.py`, montada por `tests/urls.py`) sin `X-XSRF-TOKEN` → 403; con la cookie y la cabecera correctas → 200. Usar `Client(enforce_csrf_checks=True)`.
  - `test_security_headers_present`: la CSP, `Permissions-Policy`, `Referrer-Policy` y `X-Frame-Options` exactas en `/api/auth-info`.
  - `test_every_api_route_is_closed_by_default` (Review Focus 1): recorre `get_resolver()` y para toda ruta bajo `api/` fuera de `["api/authenticate", "api/auth-info"]` exige `GET` sin sesión ∈ {401, 405}, nunca 200.
  - `test_utils_session_uses_db_authorities`: un principal de sesión admin → `has_current_user_any_of_authorities(req, "ROLE_ADMIN") is True`.
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Implementar** middleware, autenticación, permisos, utilidades y vistas de cuenta.
- [ ] **Step 4: Verificar.** `uv run pytest tests -v` → PASS.
- [ ] **Step 5: Commit.** `feat(security): session authentication, csrf, security headers and account endpoints`

### Task 7: Refresh de tokens y logout global

**Files:**
- Modify: `template/app/core/security/middleware.py` (agregar `TokenRefreshMiddleware`), `template/app/core/security/oidc.py`
- Create: `template/app/core/security/logout.py`
- Test: `template/tests/test_refresh.py`, `template/tests/test_logout.py`

**Interfaces:**
- Consumes: `load_tokens`, `store_tokens`, `is_expired`, metadata de `oauth`.
- Produces:
  - `refresh_tokens(tokens: TokenSet) -> TokenSet` (grant `refresh_token` contra el `token_endpoint`).
  - `TokenRefreshMiddleware`: si hay principal de sesión y `is_expired(tokens, now)`, llama a `refresh_tokens` y guarda. Si falla, registra `logger.warning("oidc token refresh failed", extra={"login": <login>})` **sin** el token y la petición sigue autenticada (comportamiento observable de `OAuth2RefreshTokensWebFilter`, SEC-14).
  - `POST {APP_PATH}/api/logout` → `{"logoutUrl": str}`. Con `end_session_endpoint` en la metadata, arma `f"{end_session_endpoint}?{urlencode({'id_token_hint': id_token, 'post_logout_redirect_uri': base + APP_PATH})}"`, donde `base = Origin` si está en `ALLOWED_ORIGINS` y si no `SITE_URL` (SEC-06). Sin `end_session_endpoint`, `logoutUrl == ""`. Siempre `session.flush()`.

- [ ] **Step 1: Escribir las pruebas que fallan** (token endpoint con `responses`)
  - `test_expired_token_is_refreshed_once`: sesión con `expires_at` vencido → una llamada al token endpoint con `grant_type=refresh_token`, y la sesión queda con el nuevo `access_token`.
  - `test_valid_token_is_not_refreshed`: cero llamadas.
  - `test_refresh_failure_keeps_request_authenticated_and_logs`: el token endpoint responde 400 → `GET /api/account` responde 200 y hay un log `WARNING` sin el refresh token.
  - `test_logout_builds_encoded_url_with_allowed_origin`: `Origin: http://localhost:9000` → `logoutUrl` empieza por el `end_session_endpoint`, incluye `post_logout_redirect_uri=http%3A%2F%2Flocalhost%3A9000%2Fapp_path` y la sesión queda vacía.
  - `test_logout_ignores_unknown_origin` (Review Focus 4): `Origin: https://evil.example` → usa `SITE_URL`.
  - `test_logout_without_end_session_endpoint`: `logoutUrl == ""`.
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Verificar.** → PASS.
- [ ] **Step 5: Commit.** `feat(security): refresh expired tokens and global oidc logout with origin allowlist`

### Task 8: Errores problem+json y cabeceras de alerta

**Files:**
- Create: `template/app/core/errors/{__init__,exceptions,handler,alerts}.py`
- Modify: `template/config/settings.py` (`REST_FRAMEWORK["EXCEPTION_HANDLER"]`)
- Test: `template/tests/test_errors.py` (con vistas de prueba en `template/tests/error_views.py`, montadas solo en tests)

**Interfaces:**
- Produces:
  - `BadRequestAlertError(message: str, entity_name: str, error_key: str)` y `BusinessError(message: str)`.
  - `problem_exception_handler(exc, context) -> Response | None`: `Content-Type: application/problem+json`; campos `type`, `title`, `status`, `detail`, `path` (ruta de la petición), `message` (`error.validation` para validación, `error.http.<status>` en los demás casos), `fieldErrors` (lista de `{"objectName","field","message"}`) cuando hay errores de campo. `type`: `https://www.jhipster.tech/problem/constraint-violation` en validación, `https://www.jhipster.tech/problem/problem-with-message` en los demás. Códigos de DRF a `message` de campo: `required`/`null`→`NotNull`, `blank`→`NotBlank`, `max_length`/`min_length`→`Size`, `max_value`→`Max`, `min_value`→`Min`, `invalid`→`Pattern`; los demás quedan tal cual.
  - Fuera de `dev`, una excepción no controlada responde 500 con `detail` genérico (`"Internal server error"`), sin el mensaje ni la clase (SEC-10).
  - `alert_headers(action: Literal["created","updated","deleted"], entity_name: str, entity_id: str) -> dict[str, str]` → `{"X-{APP_NAME}-alert": f"{APP_NAME}.{entity_name}.{action}", "X-{APP_NAME}-params": entity_id}`.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_validation_error_shape`: 400; `message=="error.validation"`; `type` de constraint-violation; `fieldErrors==[{"objectName":"sample","field":"name","message":"NotNull"}]`.
  - `test_not_found_shape`: 404, `message=="error.http.404"`, `path` igual a la ruta pedida.
  - `test_unhandled_error_hides_details_in_prod`: con `DJANGO_ENV=prod`, `detail=="Internal server error"` y `"boom" not in response.text`.
  - `test_alert_headers`: `alert_headers("created","estudiante","5") == {"X-baseApp-alert":"baseApp.estudiante.created","X-baseApp-params":"5"}`.
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Verificar.** → PASS.
- [ ] **Step 5: Commit.** `feat(errors): problem+json exception handler and alert headers`

**Validación del usuario (Hito 3):** con Oracle, Keycloak y el servidor arriba:
1. En el navegador, abrir `http://localhost:8080/app_path/oauth2/authorization/oidc` e iniciar sesión con `admin`/`admin`. Debe volver a `/app_path/`; la página puede dar 404 porque la SPA llega en el Hito 5.
2. En la misma pestaña, abrir `http://localhost:8080/app_path/api/account`: JSON con `login: "admin"`, `code: "A00000001"` y `ROLE_ADMIN`.
3. En DevTools, comprobar que la cookie de sesión es `HttpOnly`, que `XSRF-TOKEN` es legible y que no hay tokens en `localStorage`.
4. `uv run pytest tests -v` todo en verde.

---

# Hito 4 — Resource server JWT

### Task 9: Validación de JWT y autoridades por claims

**Files:**
- Create: `template/app/core/security/jwt.py`
- Modify: `template/app/core/security/drf.py` (implementar `BearerJwtAuthentication`)
- Test: `template/tests/test_jwt.py` (genera una llave RSA en el fixture y simula el JWKS y el discovery con `responses`)

**Interfaces:**
- Consumes: `get_authorities_by_username`, `AppPrincipal`.
- Produces:
  - `decode_and_validate(token: str) -> Mapping[str, Any]` con `joserfc`: JWKS de `jwks_uri` (descubierto y cacheado 1 h); algoritmos permitidos `["RS256","RS384","RS512","ES256"]`; `iss == OIDC_ISSUER_URI`; `aud` intersecta `{"account","api://default"}`; `exp` vigente. Si algo falla, lanza `AuthenticationFailed`.
  - `roles_from_claims(claims: Mapping[str, Any]) -> frozenset[str]`: `groups`, si no `roles`, si no `https://www.jhipster.tech/roles`; filtra `ROLE_`.
  - `BearerJwtAuthentication.authenticate` → `AppPrincipal(login=claims["sub"], claim_authorities=roles_from_claims(c), authorities=claim_authorities | get_authorities_by_username(sub), attributes=claims, via="jwt")`.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_valid_jwt_account_merges_claims_and_db`: un token de `admin` con `roles=["ROLE_EXTRA","OTRO"]` → `/api/account` 200 y `authorities==["ROLE_ADMIN","ROLE_EXTRA","ROLE_USER"]`.
  - `test_wrong_audience_is_401`, `test_expired_is_401`, `test_bad_signature_is_401`, `test_alg_none_is_401`, `test_wrong_issuer_is_401`.
  - `test_utils_jwt_uses_claims_only`: un JWT de `admin` sin `ROLE_ADMIN` en los claims → `has_current_user_any_of_authorities(req,"ROLE_ADMIN") is False`, aunque la BD le da `ROLE_ADMIN` (divergencia heredada).
  - `test_groups_claim_takes_precedence`: `{"groups":["ROLE_A"],"roles":["ROLE_B"]}` → `{"ROLE_A"}`.
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Verificar.** → PASS.
- [ ] **Step 5: Commit.** `feat(security): jwt resource server with audience validation and claim roles`

**Validación del usuario (Hito 4):**
```bash
# web_app no permite el grant password; admin-cli del mismo realm sí (público, emite aud "account")
TOKEN=$(curl -s -d grant_type=password -d client_id=admin-cli -d username=admin -d password=admin \
  http://localhost:9080/realms/jhipster/protocol/openid-connect/token | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -s -H "Authorization: Bearer $TOKEN" http://localhost:8080/app_path/api/account
curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer x.y.z" http://localhost:8080/app_path/api/account   # 401
```
(Si el token de `admin-cli` no trae `aud` con `account`, el ejecutor lo verifica decodificándolo y documenta en el README el comando que sí funcione, sin cambiar el realm.)

---

# Hito 5 — SPA servida y E2E de muestra

### Task 10: Copiar la SPA y servirla desde Django

**Files:**
- Create (copiados de `main` con `git archive`; los cambios se limitan a rutas y nombres):
  - `template/frontend/` ← `src/main/webapp/`
  - `template/vite/` (`environment.ts` → `environment.ts.jinja`, con `PATH` por defecto `{{ app_path }}`; en `vite.config.ts`, `utils.root('src/main/webapp')` → `utils.root('frontend')` y `outDir` → `utils.root('build/static/')`)
  - `template/package.json.jinja` (`name: {{ project_slug }}`, `config.context_path: {{ app_path }}`, `config.backend_port: {{ server_port }}`; se quitan los scripts de Maven, Jib y Java), `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `pnpmw`, `pnpmw.cmd`, `tsconfig*.json`, `eslint.config.js`, `.prettierrc`, `.prettierignore`, `vitest.config.ts`, `playwright.config.ts` (`testDir: './tests/e2e'`, salida en `build/`)
  - `template/tests/e2e/` ← `src/test/javascript/e2e/{account/logout.spec.ts,layout/layout.spec.ts,support/,config/,global-teardown.ts}`, con los imports de `environment` corregidos a la nueva profundidad
- Create: `template/app/core/spa/{__init__,views,urls}.py`
- Modify: `template/config/settings.py` (`whitenoise.middleware.WhiteNoiseMiddleware`; `STATIC_URL = APP_PATH + "/"`; `STATIC_ROOT = BASE_DIR / "build" / "static"`), `template/config/urls.py` (el catch-all va al final)
- Test: `template/tests/test_spa.py` (fixture que crea un `build/static/index.html` falso en `tmp_path` y sobreescribe `STATIC_ROOT`)

**Interfaces:**
- Produces: `spa_index(request) -> HttpResponse` sirve `STATIC_ROOT/index.html` para rutas que **no** empiezan por `api`, `management`, `v3/api-docs`, `login` ni `oauth2`, y que no contienen `.` (regla de `SpaWebFilter`).

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_root_serves_index`: `GET /app_path/` → 200 con el contenido del `index.html` falso.
  - `test_client_route_serves_index`: `GET /app_path/admin/health` → `index.html`.
  - `test_api_is_not_rewritten` (Review Focus 5): `GET /app_path/api/nope` sin sesión → 401.
  - `test_dotted_path_is_not_rewritten`: `GET /app_path/missing.js` → 404.
- [ ] **Step 2: Correr y ver que fallan.** → FAIL.
- [ ] **Step 3: Copiar la SPA desde `main` e implementar `spa_index` y WhiteNoise.**
- [ ] **Step 4: Verificar pruebas Python.** `uv run pytest tests/test_spa.py -v` → PASS.
- [ ] **Step 5: Verificar el build del frontend.** `./pnpmw install && ./pnpmw run webapp:build && ./pnpmw test` → build en `build/static/index.html` y Vitest en verde.
- [ ] **Step 6: Verificar los E2E de muestra.** Con Oracle, Keycloak y `uv run uvicorn config.asgi:application --port 8080`: `./pnpmw run e2e -- tests/e2e/account tests/e2e/layout` → PASS.
- [ ] **Step 7: Commit.** `feat(frontend): serve the base spa from django and run sample e2e`

**Validación del usuario (Hito 5):**
```bash
./pnpmw install && ./pnpmw run webapp:build
uv run uvicorn config.asgi:application --port 8080
# Navegador: http://localhost:8080/app_path → login admin/admin → menú lateral, nombre "Administrador", logout vuelve al inicio
./pnpmw run e2e -- tests/e2e/account tests/e2e/layout
```

---

# Hito 6 — Una entidad generada

### Task 11: Autodescubrimiento de entidades (backend y SPA)

**Files:**
- Create: `template/app/core/entities_registry.py`
- Modify: `template/config/settings.py` (`INSTALLED_APPS += discover_entity_apps(BASE_DIR / "app" / "entities")`), `template/config/urls.py` (incluye `entity_urlpatterns()` bajo `api/`), `template/frontend/app/shared/layout/menus/entities.tsx` (`entityItems` desde `import.meta.glob('../../../entities/*/index.ts', { eager: true })`), `template/frontend/app/entities/reducers.ts` (reducers desde el mismo glob)
- Test: `template/tests/test_entities_registry.py`, `template/frontend/app/entities/registry.spec.ts`

**Interfaces:**
- Produces:
  - `discover_entity_apps(entities_dir: Path) -> list[str]`: `"app.entities.<dir>"` por cada subcarpeta con `apps.py`, en orden alfabético.
  - `entity_urlpatterns() -> list[URLPattern | URLResolver]`: incluye `app.entities.<x>.urls` de cada app descubierta.
  - **Contrato de una entidad en la SPA:** `frontend/app/entities/<kebab>/index.ts` exporta `default` de tipo `IEntity` (`id`, `translateKey`, `to`, `Component`, `authorities`) y `export const reducer` con `{ [stateKey]: Reducer }`.

- [ ] **Step 1: Escribir las pruebas que fallan**
  - `test_discover_entity_apps`: en `tmp_path` con `a/apps.py`, `b/apps.py` y `c/` (sin `apps.py`) → `["app.entities.a","app.entities.b"]`.
  - `registry.spec.ts`: con un módulo simulado, `entityItems` contiene su `default` y `entitiesReducers` contiene su `reducer`.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_entities_registry.py -v` y `./pnpmw test` → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Verificar.** → PASS. La SPA sigue compilando sin entidades.
- [ ] **Step 5: Commit.** `feat(core): autodiscover entity apps in backend and spa`

### Task 12: Subplantilla de entidad (alcance mínimo)

**Alcance:** tipos `String`, `Integer`, `Long`, `BigDecimal`, `Boolean`, `LocalDate`, `Instant`; validaciones `required`, `minlength`, `maxlength`, `min`, `max`; `pagination: pagination | no`. Sin relaciones, filtros, `banner` ni `BannerRef`: si aparecen, la generación falla con un mensaje (llegan en el plan 3).

**Files:**
- Create: `entity/copier.yml` (`_subdirectory: template`; `_answers_file: .copier-answers.entity-{{ entity_kebab }}.yml`; una pregunta por clave del esquema de la skill (`schema_version`, `entity`, `documentation`, `table`, `banner`, `read_only`, `pagination`, `filtering`, `authorities`, `primary_key`, `fields` y `relationships` de tipo `yaml`); valores derivados ocultos (`when: false`): `entity_snake`, `entity_kebab`, `entity_camel`, `entity_plural`; validadores que rechazan lo que la subplantilla v1 aún no soporta)
- Create en `entity/template/`:
  - `app/entities/{{ entity_snake }}/{__init__,apps,models,serializers,services,views,urls}.py.jinja` y `migrations/{__init__,0001_initial}.py.jinja`
  - `frontend/app/entities/{{ entity_kebab }}/{index.ts,{{ entity_kebab }}.reducer.ts,{{ entity_kebab }}.tsx,{{ entity_kebab }}-detail.tsx,{{ entity_kebab }}-update.tsx,{{ entity_kebab }}-delete-dialog.tsx}.jinja`
  - `frontend/i18n/{es,en}/{{ entity_camel }}.json.jinja`
  - `tests/entities/test_{{ entity_snake }}_api.py.jinja`
  - `tests/e2e/entities/{{ entity_kebab }}.spec.ts.jinja`
  - `{{ _copier_conf.answers_file }}.jinja`
- Create: `tests/test_entity_generation.py` (repositorio de la plantilla)

**Interfaces:**
- Consumes: `alert_headers`, `BadRequestAlertError`, `IsAuthenticatedPrincipal`, contrato `IEntity`/`reducer` de Task 11.
- Produces (contrato REST de JHipster; `<plural>` = kebab en plural con `s` final):
  - `GET /api/<plural>?page=0&size=20&sort=id,asc` → lista, con `X-Total-Count` y `Link` (`rel="next"|"prev"|"last"|"first"`) si hay paginación.
  - `GET /api/<plural>/{id}` → 200 o 404 problem.
  - `POST /api/<plural>` → 201, `Location` y `alert_headers("created")`. Con `id` en el cuerpo → 400 `BadRequestAlertError(error_key="idexists")`.
  - `PUT /api/<plural>/{id}` → 200 y `alert_headers("updated")`. Sin `id` → 400 `idnull`; `id` distinto del de la ruta → 400 `idinvalid`; inexistente → 400 `idnotfound`.
  - `PATCH /api/<plural>/{id}` → 200, actualización parcial.
  - `DELETE /api/<plural>/{id}` → 204 y `alert_headers("deleted")`.
  - Las escrituras del servicio van en `transaction.atomic()` (SEC-12).
  - Mapeo de tipos, validaciones y nombres: exactamente `template/.agents/skills/jdl-to-copier/references/type-mapping.md` para el subconjunto de esta tarea. Los nombres de campo del YAML son camelCase: el atributo Django es snake_case (`fecha_ingreso`), la columna `UPPER_SNAKE` (`FECHA_INGRESO`) y el JSON de la API camelCase (`fechaIngreso`), como JHipster. Tabla por defecto: `APP_<ENTITY_UPPER_SNAKE>`.
  - UI MUI: mismos `data-cy` que genera JHipster (`entityTable`, `entityCreateButton`, `entityDetailsButton`, `entityEditButton`, `entityDeleteButton`, `entityCreateSaveButton`, `entityConfirmDeleteButton`, `<campo>` en cada input).
  - Nombres derivados (los calcula `copier.yml`): `entity_snake`, `entity_kebab`, `entity_camel`, `entity_plural`.

- [ ] **Step 1: Escribir las pruebas que fallan** en `tests/test_entity_generation.py`: generar un proyecto en `tmp_path` y luego la entidad con `examples/estudiante.yml`.
  - `test_entity_files_created`: existen `app/entities/estudiante/models.py`, `migrations/0001_initial.py`, `frontend/app/entities/estudiante/index.ts` y `.copier-answers.entity-estudiante.yml`.
  - `test_out_of_scope_options_rejected`: un YAML válido según el esquema pero con `relationships` → error de validación de Copier (fuera del alcance v1).
  - `test_example_matches_skill_schema`: `examples/estudiante.yml` valida contra `entity-yaml.schema.json`.
  - `test_regenerating_one_entity_keeps_others`: generar `Estudiante` y `Programa`, luego `copier update --answers-file .copier-answers.entity-estudiante.yml --defaults` → los archivos de `programa` no cambian.
- [ ] **Step 2: Correr y ver que fallan.** `uv run pytest tests/test_entity_generation.py -v` → FAIL.
- [ ] **Step 3: Crear el ejemplo con la skill.** Escribir `examples/estudiante.jdl`:
  ```jdl
  entity Estudiante {
    nombre String required maxlength(100)
    codigo String required minlength(3) maxlength(9)
    creditos Integer min(0) max(300)
    activo Boolean
    fechaIngreso LocalDate
  }
  pagination Estudiante with pagination
  ```
  Seguir `jdl-to-copier` (JSON con el JHipster de `app_base_jh` en un directorio scratch, luego el script) y guardar el resultado como `examples/estudiante.yml`. El reporte debe salir sin bloqueos.
- [ ] **Step 4: Implementar la subplantilla.** La prueba generada `test_estudiante_api.py` cubre: crear (201 y cabeceras de alerta), listar paginado (`X-Total-Count`, `Link`), obtener, `PUT` con `id` distinto (400 `idinvalid`), validación (`nombre` faltante → `fieldErrors[0].message == "NotNull"`), borrar (204), y sin sesión → 401.
- [ ] **Step 5: Verificar en la plantilla.** `uv run pytest tests/test_entity_generation.py -v` → PASS.
- [ ] **Step 6: Commit.** `feat(entity): copier subtemplate generating a crud entity`

### Task 13: Entidad de ejemplo de punta a punta

**Files:**
- Modify: `scripts/gen.sh` (opción `--with-example` que aplica `examples/estudiante.yml` con `copier copy --trust --data-file "$REPO/examples/estudiante.yml" --answers-file .copier-answers.entity-estudiante.yml "$REPO/entity" <OUT>`, donde `REPO` es la ruta **absoluta** del repositorio: una ruta relativa rompe `copier update`)

- [ ] **Step 1: Generar el proyecto con la entidad.** `scripts/gen.sh --with-example` → `../_generated/base/app/entities/estudiante/` existe.
- [ ] **Step 2: Migrar y probar el backend.** `uv run python manage.py migrate && uv run pytest tests -v` → PASS, incluido `tests/entities/test_estudiante_api.py`.
- [ ] **Step 3: Probar la SPA.** `./pnpmw run webapp:build && ./pnpmw run e2e -- tests/e2e/entities` → PASS (crear, ver en la lista, borrar).
- [ ] **Step 4: Commit.** `feat(examples): add estudiante example entity and generation script option`

**Validación del usuario (Hito 6):**
```bash
cd /home/curaca/semillero/app_base_copier && scripts/gen.sh --with-example
cd ../_generated/base && uv sync && uv run python manage.py migrate
./pnpmw run webapp:build && uv run uvicorn config.asgi:application --port 8080
# Navegador: login admin → menú "Estudiante" → crear, editar, borrar; la validación muestra los errores
```

---

# Hito 7 — Calidad mínima y guía del proyecto

### Task 14: Reglas de arquitectura, pre-commit y documentación del proyecto generado

**Files:**
- Create: `template/.importlinter` (contratos: `app.core` no importa de `app.entities`; en cada entidad, `views` → `services` → `models`, sin saltarse capas), `template/.pre-commit-config.yaml` (ruff, ruff-format, mypy, prettier y eslint vía `./pnpmw`), `template/AGENTS.md.jinja`, `template/CLAUDE.md` (`@AGENTS.md`), `template/README.md.jinja`, `template/sonar-project.properties.jinja`
- Modify: `tests/test_generation.py`

**Interfaces:** `AGENTS.md` dice: comandos (`uv`, `./pnpmw`, compose); no editar `app/core/` en el proyecto, los cambios van a la plantilla; commits de una línea en estilo convencional; las autoridades heredadas de la spec §6.4 con referencia al doc `01`, §6; cómo generar una entidad y cómo actualizar (`copier update`).

- [ ] **Step 1: Escribir la prueba que falla.** `test_generated_project_passes_quality_gates` (marcada `slow`): genera el proyecto con el ejemplo y corre `uv run ruff check .`, `uv run mypy app config` y `uv run lint-imports` → exit 0.
- [ ] **Step 2: Correr y ver que falla.** → FAIL.
- [ ] **Step 3: Crear los archivos y corregir lo que reporten las herramientas.**
- [ ] **Step 4: Verificar.** `uv run pytest tests -v -m slow` → PASS.
- [ ] **Step 5: Commit.** `chore(template): architecture contracts, pre-commit and project guide`

**Validación del usuario (Hito 7):** leer `../_generated/base/AGENTS.md` y `README.md`; `uv run lint-imports` y `pre-commit run --all-files` en verde dentro del proyecto generado.

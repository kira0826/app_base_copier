# Diseño: plantilla Copier Django + DRF a partir de `app_base_jh`

Fecha: 2026-12-17. Estado: diseño para aprobación.
Repositorio destino: `app_base_copier`. Referencia: `app_base_jh` en `main` @ `7c3c360` (JHipster 9.4.0, Java 21, Spring Boot 4.1.1).
Antecedentes: documentos `01` a `05`, `technology-options.md` y `qa-security-review.md` en `app_base_migration`.

**Referencia siempre desde la rama `main` de `app_base_jh`.** El usuario trabaja en otras ramas de ese repositorio, así que su directorio de trabajo puede no estar en `main`. Se lee con `git -C app_base_jh show main:<ruta>` o desde un worktree aparte de `main` (por ejemplo `git -C app_base_jh worktree add <scratch>/app_base_jh-main main`), nunca del directorio de trabajo. Si `main` avanza más allá de `7c3c360`, se anota el nuevo commit de referencia en este documento.

Convención: lo marcado **(propuesta de Claude)** no lo decidió el usuario; se puede corregir en la revisión. Lo demás son decisiones del usuario tomadas en la conversación del 2026-12-17.

## 1. Intención

Los proyectos nuevos, sobre todo los que usan IA, se escribirán en Python. Hoy un proyecto nace de `app_base_jh`, una base generada con JHipster que ya trae integradas la autenticación OIDC (Keycloak en local, WSO2 en producción), los roles desde base de datos, Banner, el manejo de errores, el logging, la administración y la SPA React.

Se quiere **la misma base en otro stack**: una plantilla Copier que genere un monolito Django + DRF con las mismas capacidades y el mismo comportamiento de seguridad, y un generador de entidades que reemplace a `jhipster entity`.

**La variante Python parte de `app_base_jh`.** Cada pieza se construye leyendo el código Java (y su comportamiento observable) y se acepta cuando lo reproduce. No es una comparación periódica entre dos backends: la base Java es el punto de partida, no un sistema que se vigila.

## 2. Metas, no-metas y anti-metas

**Metas**
1. `copier copy` genera un monolito Django + DRF con dos perfiles: **fullstack** (backend + la SPA React de `app_base_jh`) y **solo backend** (misma seguridad, sin SPA).
2. Autenticación y autorización pensadas igual que en `app_base_jh`, incluido el modo local con Keycloak y el mismo realm.
3. Subplantilla Copier de entidad, equivalente a `jhipster entity`, alimentada por un YAML que es el archivo de respuestas de Copier.
4. Skill formal `jdl-to-copier` que convierte JDL de JHipster a esos YAML.
5. `copier update` lleva las mejoras de la plantilla (incluidos parches de seguridad) a los proyectos y a cada entidad.
6. **Algo usable y probable lo antes posible.** Se prioriza tener pronto un proyecto generado con login funcionando y una entidad CRUD, por encima de cubrir cada detalle.

**No-metas (por ahora)**
- Despliegue: no se genera `Dockerfile` de producción ni `Jenkinsfile`. Se hará con imagen de contenedor cuando Infraestructura confirme el servidor.
- Librería común versionada (`icesi-platform`): todo el código vive en la plantilla.
- Migrar aplicaciones Java existentes.
- Unificar la divergencia de autoridades entre sesión y JWT (se replica tal cual, §6.4).
- Pasar las pantallas de administración de react-bootstrap a MUI.
- Microservicios, Elasticsearch, WSO2 API Manager.
- Replicar todas las pruebas de `app_base_jh` (§10).

**Anti-metas (lo haría un fracaso aunque funcione)**
- Que la SPA necesite cambios para hablar con el backend Django (salvo configuración de build/proxy).
- Tokens OIDC accesibles desde JavaScript del navegador.
- Rutas abiertas por defecto: lo no declarado público exige autenticación.
- Desactivar la verificación TLS (no se porta `DevSslBypassConfiguration`; ver §13).
- Que generar una entidad obligue a editar a mano archivos compartidos (rutas, reducers, menú, URLs).

## 3. Restricciones

- **Stack:** Python 3.14 **(propuesta de Claude)**; Django 6.1.x, con la primera versión estable de la plantilla sobre **Django 6.2 LTS** (abril de 2027, seguridad hasta abril de 2030); desde 2028 una actualización anual (DEP 20). DRF 3.18.x (declara Django 5.2–6.1). **Authlib** para OIDC y JWT. `python-oracledb` en modo thin **(propuesta de Claude)**. Copier ≥ 9.19.1, fijado.
- **Condición de salida para pasar a 6.2:** DRF y `python-oracledb` declaran soporte para Django 6.2.
- **Base de datos:** Oracle. Se asume que el Oracle de Banner en producción es **19c o superior**, el mínimo que exige Django 6.1 (supuesto del usuario, 2026-12-17; se confirma en la fase WSO2/Infraestructura, §10). Las tablas Banner (`SPRIDEN`, `SPBPERS`, `ZSRFOTOS`, `GORIROL`, `GTVSQRU`) y las compartidas `APP_USER`, `APP_ROLE`, `APP_USER_ROLE` existen fuera de la app (sinónimos públicos en `01_init_data.sql`): `managed = False`, nunca se migran.
- **Frontend:** la SPA de `app_base_jh` (React 19, MUI 9, Redux Toolkit, `react-jhipster`, Vite 8) se conserva casi sin cambios; se sigue construyendo con `./pnpmw`.
- **Sin usuarios locales:** `skipUserManagement: true` en la base. No hay tabla de usuarios de Django; el usuario se arma por petición desde la sesión o el JWT.
- El código de seguridad vive en el proyecto generado bajo `app/core/` y se considera gestionado por la plantilla.

## 4. Enfoques considerados

| Decisión | Opciones | Elegida | Por qué |
| --- | --- | --- | --- |
| Framework | FastAPI; Django + DRF | **Django + DRF** | Sesiones en servidor, CSRF y cabeceras de seguridad nativos. Con FastAPI el BFF y el CSRF se construían a mano. Se pierde algo de async (aceptable: vistas async y streaming bajo ASGI cubren las llamadas a modelos) |
| Versión | 5.2 LTS + `mozilla-django-oidc`; 6.x + Authlib; 6.x + `django-allauth` | **6.1 → 6.2 LTS + Authlib** | 5.2 vence en abril de 2028; `mozilla-django-oidc` no declara Django 6 y su refresco usa `prompt=none`, distinto del refresh token de JHipster; allauth es demasiado grande para solo OIDC |
| Dónde vive la seguridad | Todo en la plantilla; plantilla + librería; híbrido | **Todo en la plantilla** | Un solo repositorio, nada que publicar. Costo aceptado: los parches llegan con `copier update` junto con el resto de cambios |
| Cómo se describe una entidad | Preguntas interactivas; JDL; YAML | **YAML = archivo de respuestas de Copier** | Nativo de Copier (`--data-file`, `--answers-file`, `update` por entidad). JDL se cubre con la skill `jdl-to-copier` |
| Cómo se escribe la plantilla | Proyecto ejecutable con poco Jinja; Jinja en todo; port y luego extracción | **Proyecto ejecutable con poco Jinja** | El código de seguridad se prueba directamente; la extracción posterior sería una segunda pasada propensa a errores |
| Cómo se conectan las entidades | Autodescubrimiento; needles con script | **Autodescubrimiento** | Copier solo crea archivos; los needles no los ve el merge de `copier update` |
| Perfil solo backend | Solo resource server JWT; igual que fullstack sin SPA | **Igual que fullstack sin SPA** | Permite conectar después un frontend propio que use la sesión |
| Roles sesión vs JWT | Replicar; unificar claims+BD; unificar solo BD | **Replicar** | Paridad; la divergencia queda documentada como heredada |
| UI de entidades | Bootstrap como JHipster; MUI | **MUI** | Consistencia con el layout; mismos `data-cy` y mismo contrato de API |
| Banner | Siempre; opcional | **Opción `usa_banner` (sí por defecto)** | Habrá proyectos que no lo usen |
| Llaves compuestas | Solo Banner; también entidades nuevas | **Solo Banner (solo lectura)** | Django 6.1 no permite `ForeignKey` hacia llaves compuestas ni migrarlas |
| Despliegue | Contenedor; systemd; ambos | **Contenedor, más adelante** | Fuera de alcance hasta que Infraestructura confirme |
| Fallos conocidos de la base Java | Replicar todo; corregir todo | **Corregir lo que no cambie el contrato con la SPA; replicar y documentar lo que sí** | Regla del usuario (§6.8) |

## 5. Estructura

### 5.1 Repositorio de la plantilla (`app_base_copier`)

```text
app_base_copier/
├── copier.yml                    # preguntas del proyecto; _subdirectory: template
├── template/                     # la base con valores por defecto (fullstack, usa_banner=sí)
│   ├── manage.py, pyproject.toml.jinja, uv.lock
│   ├── config/                   # settings (pocos .jinja), urls, asgi/wsgi
│   ├── app/
│   │   ├── core/                 # gestionado por la plantilla
│   │   │   ├── security/         # OIDC/BFF, refresh, JWT, CSRF, cabeceras, roles, logout
│   │   │   ├── errors/           # problem+json, alertas X-*-alert
│   │   │   ├── logging/          # entrada/salida, filtro CRLF
│   │   │   ├── management/       # /management/* con formato Actuator/JHipster
│   │   │   ├── account/          # /api/account, /api/authenticate, /api/auth-info, /api/logout
│   │   │   ├── banner/           # excluido si usa_banner = no
│   │   │   └── entities_registry.py
│   │   └── entities/             # vacío; aquí aterrizan las entidades generadas
│   ├── frontend/                 # la SPA; excluida si perfil = backend
│   ├── docker/                   # compose: Oracle Free + Keycloak (realm de app_base_jh)
│   ├── tests/
│   ├── .agents/skills/           # jdl-to-copier (y la skill base adaptada, §11)
│   └── AGENTS.md, CLAUDE.md, .pre-commit-config.yaml, sonar-project.properties
├── entity/                       # subplantilla de entidad (su propio copier.yml)
├── tests/                        # genera las 4 combinaciones y corre sus pruebas
└── docs/
```

Cómo tener dos plantillas en un repositorio (subdirectorio por plantilla, o un `_subdirectory` calculado) lo decide el constructor tras verificarlo con Copier 9.19.

### 5.2 Preguntas de `copier copy`

| Pregunta | Tipo | Defecto | Efecto |
| --- | --- | --- | --- |
| `project_name` | str | — | Nombre visible, `pyproject.toml`, README |
| `project_slug` | str | derivado | Nombre de distribución, nombre del compose |
| `app_path` | str | `/{{project_slug}}` | *Context path* (`server.servlet.context-path`). También define el proyecto para filtrar `app_user_role`: `upper(app_path sin "/")` o `*`, igual que la base Java |
| `profile` | `fullstack` \| `backend` | `fullstack` | Excluye `frontend/` y el servido de la SPA |
| `usa_banner` | bool | `true` | Excluye `app/core/banner/` y cambia el armado de `/api/account` y de roles |
| `server_port` | int | 8080 | Puerto local |

El paquete Python se llama siempre `app` y la configuración `config`: no hay renombrado masivo. Idiomas fijos `es` (nativo) y `en`.

### 5.3 Capas

`views` (DRF) → `services` → `models`/managers (el manager hace de repositorio), con `app/core` transversal. Se hace cumplir con `import-linter`, en el papel de `TechnicalStructureTest` (ArchUnit) **(propuesta de Claude)**.

## 6. Paridad con `app_base_jh`

Método: el constructor lee la clase Java, su prueba y, cuando aplique, captura la respuesta real de `app_base_jh` levantado en local para usarla como referencia.

### 6.1 Contratos que la SPA espera (sin cambios en la SPA)

1. Cookie `XSRF-TOKEN` legible por JS y cabecera `X-XSRF-TOKEN` en peticiones que modifican datos.
2. `GET /api/account`: misma forma JSON (código, nombre, foto, autoridades, idioma).
3. `GET /api/auth-info`, `GET /api/authenticate`.
4. `POST /api/logout` → `{ "logoutUrl": ... }` con `end_session_endpoint` e `id_token_hint`.
5. Errores `application/problem+json` con `type`, `title`, `status`, `detail`, `path`, `message` (claves `error.*` i18n) y `fieldErrors`; detalles internos ocultos fuera de `dev` (`ExceptionTranslator`).
6. Cabeceras de alerta `X-<app>-alert`, `X-<app>-params`, `X-<app>-error` (`HeaderUtil` de JHipster).
7. `/management/*` que consume la SPA: `health`, `info`, `jhimetrics`, `loggers` (GET y cambio de nivel), `env`, `configprops`, `threaddump`, `jhiopenapigroups`, más `prometheus`. Mismo formato JSON. `jhimetrics` es el más costoso.
8. OpenAPI en `/v3/api-docs` (solo admin) y Swagger UI.
9. Rutas de login iguales: `/oauth2/authorization/oidc` y callback `/login/oauth2/code/oidc`, para no tocar la SPA ni el realm **(propuesta de Claude)**.
10. Rutas no-API devuelven `index.html` (`SpaWebFilter`).

### 6.2 Login y sesión (BFF)

Referencia: `SecurityConfiguration`, `OAuth2Configuration`, `OAuth2RefreshTokensWebFilter`, `LogoutResource`.

- Authorization Code con Authlib como cliente confidencial (`client_id` + `client_secret`), discovery desde `<issuer>/.well-known/openid-configuration`, `scope: openid`.
- **PKCE S256 activado por defecto, desactivable por configuración** **(propuesta de Claude)**. La base Java no lo configura explícitamente (en el realm local solo lo exigen las consolas de Keycloak); se activa porque no rompe nada y el cliente `web_app` local es público. La opción existe por si el cliente de WSO2 no lo admite.
- Identidad: el realm local mapea `sub` = nombre de usuario, que es la llave en `APP_USER`; se mantiene igual en sesión y JWT.
- Sesión con `django.contrib.sessions` en BD (tabla `django_session` en el esquema de la app). Cookie de sesión `HttpOnly`, `Secure` fuera de local, `SameSite=Lax`. Rotación del identificador al iniciar sesión. Expira a los 30 minutos de inactividad, como Tomcat.
- **Tokens cifrados en reposo** dentro de la sesión (clave desde variable de entorno) **(propuesta de Claude)**: en Java vivían en memoria; en BD quedarían en texto plano.
- Al volver del IdP, el usuario se arma con las autoridades **solo de BD** (`oidcUserService`).
- **Refresh:** en cada petición autenticada por sesión, si el access token venció (margen de 1 minuto) se renueva con el refresh token y se guarda. Si falla, replicar el comportamiento observable de `OAuth2RefreshTokensWebFilter` y su prueba unitaria (ojo: su redirección solo ocurre cuando el resolver reconoce la petición como de autorización), pero registrando el fallo en el log en lugar de tragarlo (SEC-14, §6.8).
- Sin autenticación: `/api/**` → 401; el resto → redirección a `/`.
- Logout: invalida la sesión y devuelve la URL de logout global.

### 6.3 Resource server (JWT)

Referencia: `SecurityConfiguration.authenticationConverter`, `AudienceValidator`, `CustomClaimConverter`.
- Validación con JWKS del emisor: firma, `iss`, `aud` (`AudienceValidator`), `exp`; rechazo de `alg: none`.
- Enriquecimiento de claims vía `userinfo` con caché de 1 hora.
- Principal = `sub`.

### 6.4 Autoridades (replicar tal cual, divergencia heredada)

| Camino | Autoridades | Referencia |
| --- | --- | --- |
| Sesión | Solo BD | `SecurityConfiguration.java:132-143` |
| JWT en la autorización declarativa (equivalente a `@PreAuthorize`: permission classes DRF) | Claims (`groups` → `roles` → namespace) + BD | `SecurityConfiguration.java:119-129` |
| JWT en la utilidad programática (`has_current_user_any_of_authorities`) | Solo claims | `SecurityUtils.java:107-113` |

BD = `ROLE_USER` + `app_user_role` filtrado por proyecto (derivado de `app_path`, o `*`) + audiencias de `GORIROL` (si `usa_banner`). Caché de 5 minutos, 2000 entradas. Documentar en `AGENTS.md` y en el código como **comportamiento heredado conocido** con referencia al doc `01`, §6.

### 6.5 Reglas por ruta y cabeceras

- Matriz de rutas idéntica a `SecurityConfiguration.java:80-97` (estáticos, `/i18n/**`, `/swagger-ui/**`, `/api/authenticate`, `/api/auth-info` públicos; `/api/admin/**` y `/management/**` solo `ROLE_ADMIN`; `/management/health`, `info` y `prometheus` públicos; `/api/**` autenticado). `prometheus` público se replica y se documenta como heredado (observación del doc `01`).
- CSP exacta de `application.yml:234`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` exacta de `SecurityConfiguration.java:74-78`.
- CSRF nativo de Django con `CSRF_COOKIE_NAME=XSRF-TOKEN`, cabecera `X-XSRF-TOKEN`, cookie no `HttpOnly` (la SPA la lee).

### 6.6 Datos, Banner y caché

- `USE_TZ=True`, UTC. Sin consultas perezosas fuera de la vista (equivalente a `open-in-view: false`).
- `@SQLRestriction` (`Photo`: `ACTIVA = 'A'`; también en `ID`) → manager por defecto que filtra vigentes.
- `ZSRFOTOS` y `GORIROL` con llave compuesta → `CompositePrimaryKey`, solo lectura.
- `usa_banner = no`: sin modelos Banner ni foto; `/api/account` con la misma forma: nombre y correo desde claims, código desde `preferred_username` **(propuesta de Claude)**, foto vacía; roles solo `app_user_role`.

### 6.7 Logging y errores

- Equivalente de `LoggingAspect`: registro de entrada/salida en `dev`, sin volcar binarios ni datos personales (§6.8).
- Filtro contra inyección CRLF (`CRLFLogConverter`). Rotación de archivos.
- `BusinessException` y `AlertException` con su traducción a problem+json.

### 6.8 Fallos conocidos de la base Java

Regla del usuario: **se corrige todo hallazgo de `qa-security-review.md` que no cambie el contrato con la SPA; lo que sí lo cambie se replica y se documenta como heredado.** Aplicada a los hallazgos que tocan esta base:

| Hallazgo | Qué se hace |
| --- | --- |
| SEC-04 secretos con valores por defecto en prod | Fuera de `dev` no hay valores por defecto: el arranque falla si falta un secreto |
| SEC-05 dependencias vulnerables de la SPA | Se actualizan en `package.json` y el lock mientras el build y los E2E pasen; si una actualización exige cambiar código de la SPA, se reporta en vez de forzarla |
| SEC-06 logout arma `post_logout_redirect_uri` con `Origin` sin control | Lista blanca de orígenes y URL-encoding; la respuesta `{ logoutUrl }` no cambia |
| SEC-10 errores filtran `cause.getMessage()` en prod | Mensaje genérico fuera de `dev`; misma forma problem+json |
| SEC-12 `autocommit` y BLOB sin límite | Transacciones explícitas en servicios que escriben; límite de tamaño al leer BLOB |
| SEC-14 PII en logs y refresh que se traga errores | Redacción de PII y tokens en logs; el fallo de refresh se registra |

Lo que se replica a propósito (cambiarlo alteraría el comportamiento acordado): divergencia de autoridades (§6.4), `/management/prometheus` público, CSP actual.

## 7. Generador de entidades

### 7.1 Entrada

Un YAML por entidad, que es a la vez el `--data-file` y el archivo de respuestas guardado como `.copier-answers.entity-<nombre>.yml`. Bosquejo (el formato exacto lo cierra el constructor, con un JSON Schema único que usen la subplantilla y la skill):

```yaml
entity: Estudiante
table: APP_ESTUDIANTE          # opcional
banner: false                  # true => managed=False, solo lectura
read_only: false
pagination: pagination         # pagination | infinite-scroll | no
filtering: true
primary_key: [PIDM, SEQ]       # solo permitido si banner: true
authorities: [ROLE_ADMIN]      # obligatorio si banner: true
fields:
  - name: estudiante
    type: BannerRef            # columna pidm sin FK; se resuelve al registro vigente de SPRIDEN
  - name: nombre
    type: String
    validations: { required: true, maxlength: 100 }
  - name: estado
    type: Enum
    values: [ACTIVO, INACTIVO]
relationships:
  - kind: many-to-one          # one-to-one | one-to-many | many-to-one | many-to-many
    name: programa
    target: Programa           # debe existir antes
    display_field: nombre
    required: true
```

Tipos: `BannerRef` y los de JDL (`String`, `Integer`, `Long`, `BigDecimal`, `Float`, `Double`, `Boolean`, `LocalDate`, `ZonedDateTime`, `Instant`, `Duration`, `UUID`, `Enum`, `Blob`, `AnyBlob`, `ImageBlob`, `TextBlob`). Validaciones: `required`, `minlength`, `maxlength`, `pattern`, `min`, `max`, `unique`. Unicidad compuesta en entidades no Banner: `unique_together`.

### 7.2 Salida

- **Backend:** cada entidad es una app Django en `app/entities/<nombre>/` (modelo, serializer, servicio, vista DRF, filtros, URLs, migración inicial, pruebas), descubierta al arrancar por `entities_registry` **(propuesta de Claude: una app por entidad, para que cada una tenga sus migraciones y no choquen)**. Cambios posteriores en campos requieren `makemigrations`, documentado.
- **Contrato REST igual al de JHipster:** `GET /api/<plural>` con `page`, `size`, `sort`, cabeceras `Link` y `X-Total-Count`; `GET/POST/PUT/PATCH/DELETE /api/<plural>/{id}`; filtros `campo.equals|contains|in|greaterThan|…` y `/count`; cabeceras de alerta en crear/editar/borrar. Permiso por defecto: autenticado (como JHipster).
- **Frontend (fullstack):** hoy la SPA registra rutas y reducers de entidades en `entityItems` y mediante needles; esos son los puntos que pasa a reemplazar el autodescubrimiento. `frontend/app/entities/<nombre>/` con lista, detalle, formulario y diálogo de borrado en MUI, slice Redux, rutas, entrada de menú e i18n `es`/`en`, descubiertos con `import.meta.glob`. Mismos `data-cy` que genera JHipster.
- `banner: true`: solo lectura (sin POST/PUT/PATCH/DELETE ni migración); llave compuesta permitida, con rutas de varios segmentos. **Es obligatorio declarar `authorities`** (roles que pueden leerla); la subplantilla y la skill rechazan la definición si falta, porque estas tablas tienen datos personales.
- **Referencia Banner (`type: BannerRef`):** una entidad nueva no puede tener FK hacia Banner (`SPRIDEN_PIDM` no es único por `CHANGE_IND`). Se declara un campo de tipo `BannerRef`: columna `pidm` numérica sin FK; el servicio la resuelve contra el registro vigente (`CHANGE_IND` nulo) y la API/SPA la muestran con nombre y código. Solo disponible con `usa_banner = sí`.

## 8. Skill `jdl-to-copier`

Skill formal (`SKILL.md` con frontmatter y `references/`), en el formato de la skill `base` de `app_base_jh`. Vive en la plantilla (`.agents/skills/jdl-to-copier/`) y se copia a cada proyecto **(propuesta de Claude)**.

- **Entrada:** `.jdl` o `.jhipster/*.json`. **Salida:** un YAML por entidad válido contra el JSON Schema de §7.1, y el orden de generación según dependencias de relaciones, con los comandos `copier copy` listos.
- **Referencias versionadas, con fecha de consulta:**
  - Origen: JHipster 9.4.0 (gramática JDL, tipos, validaciones, opciones), Java 21, Spring Boot 4.1.1, JPA/Hibernate (`@EmbeddedId`, `@IdClass`).
  - Destino: Copier 9.19+ (`copier.yml`, tipos `yaml`/`json`, `--data-file`, `--answers-file`, `update`), Python 3.14, Django 6.1/6.2, DRF 3.18.
  - Tabla de equivalencias: tipo JDL → campo Django/Oracle → campo DRF → tipo TypeScript; validaciones; relaciones.
  - Qué no tiene equivalente y qué se hace: `microservice`, `search`, `angularSuffix` (se ignoran con aviso); `dto`/`service` (implícitos); llave compuesta fuera de Banner (se rechaza y se propone ID + `unique_together`).

## 9. Entorno local

- `docker compose` con Oracle Free y el mismo `01_init_data.sql`, y Keycloak con `jhipster-realm.json` (cliente `web_app`, usuarios `admin`, `user` y los de audiencias). Si `usa_banner = no`, el script crea solo las tablas `APP_*`.
- `uv` para Python; `./pnpmw` para el frontend. En desarrollo, Vite hace de proxy hacia Django; en el monolito, Django sirve el build con WhiteNoise bajo `app_path` **(propuesta de Claude)**.

## 10. Calidad y pruebas

**Pruebas por muestra, no réplica completa.** Se porta una muestra representativa que demuestre que la base funciona y se puede usar pronto:

- **E2E (Playwright, de los existentes de `app_base_jh`):** login y logout (`account/logout.spec.ts`), layout y una pantalla de administración.
- **Contrato y seguridad:** `/api/account` (con y sin Banner), problem+json con `fieldErrors`, CSRF rechazado sin cabecera, JWT inválido (firma, `aud`, `exp`), refresh de token vencido, autoridades por cada uno de los tres caminos de §6.4.
- **Entidad:** CRUD de una entidad de ejemplo generada (API + E2E).
- **Plantilla:** generar las cuatro combinaciones (perfil × `usa_banner`) y que cada una arranque y pase su muestra.

**Verificación contra WSO2 (propuesta de Claude):** el primer entregable se acepta contra Keycloak local. Antes de declarar estable la plantilla, una fase con un cliente de pruebas de WSO2 comprueba `aud`, claims de roles (`groups`/`roles`), `end_session_endpoint`, PKCE y la versión de Oracle de producción.

Herramientas: Ruff, mypy con stubs de Django y DRF, pytest + pytest-django contra el Oracle del compose, `import-linter`, `pre-commit` (Ruff, Prettier, ESLint), configuración de SonarQube y escaneo Trivy local. Umbral de cobertura: lo fija el constructor sin bloquear el primer entregable. El test runner de Django crea un usuario y tablespace de pruebas en Oracle: el usuario del compose debe tener esos privilegios (ver notas de Oracle en la documentación de Django 6.1).

## 11. Gobierno de la plantilla

- Versiones de la plantilla con etiquetas semver; `copier update` se basa en ellas.
- `AGENTS.md` y `CLAUDE.md` en el proyecto generado, con las reglas de `app_base_jh` adaptadas: no editar `app/core/` en el proyecto, cambios en la plantilla; commits convencionales de una línea.
- Code owners de Arquitectura sobre `app/core/` en Bitbucket. El control de hash en CI queda para después.
- Revisar cambios en `.copier-answers.yml`.
- Adaptar la skill `base` de `app_base_jh` a Django en el proyecto generado **(propuesta de Claude; puede ir después del primer entregable)**.

## 12. Riesgos

- `/management/jhimetrics` y `threaddump` no tienen equivalente en Python. **Decisión (propuesta de Claude):** mismo formato JSON con datos equivalentes de Python (proceso, peticiones HTTP, caché, pool de Oracle); las secciones exclusivas de la JVM (GC, heap, hilos de Tomcat) van vacías y la SPA no cambia. Van después del primer entregable.
- Detalles del refresh con Authlib en Django (verificar API de renovación y concurrencia de peticiones simultáneas).
- Si el Oracle de producción resultara anterior a 19c, Django no sirve; se asume 19c+ y se confirma en la fase WSO2/Infraestructura.
- `copier update` sobre `app/core/` modificado por un equipo genera conflictos en código de seguridad.
- Credenciales de WSO2 y Oracle en el historial de `app_base_jh` (doc `03`): no copiar `application-secret.yml` con valores reales.

## 13. Decisiones del constructor ya tomadas (revisar)

- No portar `DevSslBypassConfiguration`: en local se usa HTTP contra Keycloak o se confía en el certificado de desarrollo.
- PKCE activado y desactivable; tokens cifrados en sesión; rutas de login iguales a Spring.
- Aceptación inicial contra Keycloak; fase WSO2 antes de la versión estable.
- `jhimetrics`/`threaddump` con formato igual y secciones JVM vacías, después del primer entregable.
- Una app Django por entidad; autodescubrimiento en backend y frontend.
- Python 3.14, `python-oracledb` thin, WhiteNoise, Vite como proxy en desarrollo.

## 14. Lo que queda al constructor

Mecanismo exacto de dos plantillas en un repositorio; formato final del YAML de entidad y su JSON Schema; nombre de la cookie de sesión; estructura interna de `app/core`; cómo se capturan las respuestas de referencia de `app_base_jh`; orden de entrega, siempre que el primer entregable sea un proyecto fullstack con Banner, login funcionando y una entidad generada.

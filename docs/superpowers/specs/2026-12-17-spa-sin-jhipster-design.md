# SPA sin JHipster — diseño corto

**Estado:** aprobado por el usuario el 2026-12-17. Rama `feat/spa-sin-jhipster`; `main` intacto.

## Intención

El SPA de los proyectos generados heredó de app_base_jh todo lo propio de JHipster y de Java: textos ("¡Bienvenido, Java Hipster!"), menú "JHipster", pantallas de Spring Actuator, la librería `react-jhipster` y restos de Maven/Gradle. El proyecto generado es una implementación aparte, sobre Django, fuera de JHipster: el frontend no debe conservar nada de JHipster ni de Java.

## Metas

- Ninguna referencia a JHipster o Java en el frontend generado: `frontend/`, `package.json`, `.prettierrc`, `vite/`, `pnpmw`, `tests/e2e/` y las plantillas de entidad.
- Se conservan los dos idiomas (es/en), los JSON de traducción y el selector de idioma.
- Administración queda solo con Salud (`/management/health`, que Django ya expone).

## No metas

- No reimplementar en Django métricas, logs, configuración ni OpenAPI (llegan con el plan 2).
- No cambiar la seguridad del backend ni el contrato con Keycloak/WSO2.

## Anti-metas

- Romper los roles: el claim `https://www.jhipster.tech/roles` del JWT se mantiene (backend, contrato con el IdP).
- Perder traducciones o el cambio de idioma.
- Dejar pantallas que llamen a endpoints que Django no tiene.

## Enfoques considerados

- **Administración.** A: solo Salud. B: reimplementar métricas, logs, configuración y OpenAPI en Django. C: quitar todo. **Elegido A (usuario)**: sin pantallas rotas; B es trabajo del plan 2.
- **Traducción.** A: módulo propio con la misma forma de uso. B: migrar a i18next. C: conservar `react-jhipster`. **C descartado por el usuario** ("quita todo lo de jhipster"); **A es decisión mía**: cambio mínimo de imports, sin dependencias nuevas.

## Diseño

1. **Módulo `app/shared/i18n`** reemplaza `react-jhipster`: `<Translate contentKey interpolate component>`, `translate(key, params?)`, registro de traducciones por idioma, idioma por defecto `es`, cambio de idioma y sin texto para claves faltantes (como hoy). Interpolación `{{ name }}` igual que los JSON actuales.
2. **`app/shared/util/storage.ts`**: `session.get(key, default)` / `session.set(key, value)` sobre `sessionStorage`. Tipos de paginación y orden (`IPaginationBaseState`, `ISortBaseState`) propios en `entity-utils.ts`.
3. **Administración solo con Salud**: se eliminan las pantallas metrics, configuration, logs y docs, sus acciones del reducer, sus traducciones y su E2E de soporte (swagger). El menú se titula "Administración" / "Administration".
4. **Inicio neutral**: bienvenida con el nombre del proyecto y el usuario conectado; sin enlaces de JHipster.
5. **Sin cinta de entorno**: se elimina el slice `applicationProfile` y la llamada a `management/info`.
6. **Limpieza**: `shared/jhipster/` → `shared/http/`; fuera los comentarios `jhipster-needle-*`, los IDs `jh-`/`jhi-`, las ramas `mvnw` de `pnpmw`, los comentarios Gradle/JHipster de `vite/environment.ts`, `management/` y `v3/api-docs` de `robots.txt`. Fuera las traducciones de cuentas Java (activate, password, register, reset, sessions, settings) y de las pantallas eliminadas.
7. **Dependencias**: fuera `react-jhipster`, `generator-jhipster`, `prettier-plugin-java` (y su override `*.java` en `.prettierrc`) y `swagger-ui-dist`.
8. **Prefijo de claves de entidad** `baseApp` → `entities` (`entities.estudiante.created`), en el SPA, en las plantillas de entidad y en `I18N_PREFIX` del backend.
9. **Tipos de problema** `https://www.jhipster.tech/problem/<x>` → `urn:problem-type:<x>` en el backend (`app/core/errors/handler.py`) y en el SPA.

## Se mantiene

- El claim `https://www.jhipster.tech/roles` del JWT.
- La skill `jdl-to-copier` en `.agents/`.
- Los atributos `data-cy` usados por Playwright.

## Verificación

- Prueba de la plantilla: genera proyecto + entidad y falla si aparece `jhipster`, `jhi-`, `java hipster`, `swagger`, `mvnw` o `management/info` (sin distinguir mayúsculas) en los archivos del frontend listados en Metas.
- Pruebas Vitest del módulo i18n y de `storage`.
- Proyecto generado: pytest, tsc, Vitest, build, pre-commit y E2E contra Keycloak.

## Lo que queda al constructor

Nombres internos del módulo i18n, el texto exacto del inicio y el orden de los cambios, siempre que se cumplan los puntos anteriores.

Proyectos ya generados reciben el cambio con `copier update` (proyecto) y `copier update --answers-file .copier-answers.entity-<x>.yml` (cada entidad).

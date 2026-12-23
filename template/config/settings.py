"""Django settings. Project values live in config/project.py; secrets come from the environment."""

from pathlib import Path

from app.core.entities_registry import discover_entity_apps
from config.env import django_env, load_dotenv, require
from config.project import APP_PATH, PROJECT_NAME, SERVER_PORT

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
DJANGO_ENV = django_env()
DEBUG = DJANGO_ENV == "dev"
SECRET_KEY = require("DJANGO_SECRET_KEY", "dev-only-insecure-key")
ALLOWED_HOSTS = require("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",")

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "rest_framework",
    "health_check",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "app.core",
    "app.core.security",
    "app.core.banner",
    *discover_entity_apps(Path(__file__).resolve().parent.parent / "app" / "entities"),
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "app.core.security.middleware.SecurityHeadersMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "app.core.security.middleware.TokenRefreshMiddleware",
    "app.core.security.middleware.CsrfCookieMiddleware",
]

ROOT_URLCONF = "config.urls"
# Only for the pages of installed apps (health status, Swagger UI); the SPA is not a Django template.
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}]
ASGI_APPLICATION = "config.asgi.application"
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.oracle",
        "NAME": f"{require('DB_HOST', 'localhost')}:{require('DB_PORT', '1521')}/{require('DB_SERVICE', 'FREEPDB1')}",
        "USER": require("DB_USERNAME", "system"),
        "PASSWORD": require("DB_PASSWORD", "oracle"),
        "TEST": {"USER": "test_app", "PASSWORD": "test_app", "TBLSPACE": "test_app", "TBLSPACE_TMP": "test_app_tmp"},
    }
}

# Fernet key for the tokens stored in the session (dev default is public on purpose).
TOKEN_ENCRYPTION_KEY = require("TOKEN_ENCRYPTION_KEY", "ZGV2LW9ubHktdG9rZW4ta2V5LW5vdC1mb3ItcHJvZCE=")

OIDC_ISSUER_URI = require("OIDC_ISSUER_URI", "http://localhost:9080/realms/jhipster")
OIDC_CLIENT_ID = require("OIDC_CLIENT_ID", "web_app")
OIDC_CLIENT_SECRET = require("OIDC_CLIENT_SECRET", "web_app")
OIDC_USE_PKCE = require("OIDC_USE_PKCE", "true").lower() in {"1", "true", "yes"}
# Accepted "aud" values for bearer JWTs. JHipster accepts account and api://default; "account" is
# realm-wide in Keycloak, so production should set an audience specific to this API (audience mapper).
JWT_AUDIENCES = require("JWT_AUDIENCES", "account,api://default").split(",")
SITE_URL = require("SITE_URL", f"http://localhost:{SERVER_PORT}")
ALLOWED_ORIGINS = require("ALLOWED_ORIGINS", f"http://localhost:{SERVER_PORT},http://localhost:9000").split(",")

CACHES = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "default"},
    "authorities": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "authorities",
        "TIMEOUT": 300,
        "OPTIONS": {"MAX_ENTRIES": 2000},
    },
}

LANGUAGE_CODE = "es"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Server-side session (BFF): HttpOnly cookie, 30 min idle timeout like the Tomcat session.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = DJANGO_ENV != "dev"
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 1800
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_PATH = APP_PATH

# SPA built by Vite into build/static and served by WhiteNoise under APP_PATH.
STATIC_URL = APP_PATH + "/"
STATIC_ROOT = BASE_DIR / "build" / "static"
# Static files of installed apps (Swagger UI) are served from their packages: no collectstatic step.
WHITENOISE_USE_FINDERS = True

APP_PATH_PREFIX = APP_PATH.strip("/") + "/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Security headers (same values as JHipster SecurityConfiguration).
X_FRAME_OPTIONS = "SAMEORIGIN"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True

# CSRF like CookieCsrfTokenRepository.withHttpOnlyFalse(): cookie XSRF-TOKEN, header X-XSRF-TOKEN.
CSRF_COOKIE_NAME = "XSRF-TOKEN"
CSRF_HEADER_NAME = "HTTP_X_XSRF_TOKEN"
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_PATH = APP_PATH
CSRF_COOKIE_SECURE = DJANGO_ENV != "dev"
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_TRUSTED_ORIGINS = ALLOWED_ORIGINS

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "app.core.security.drf.BearerJwtAuthentication",
        "app.core.security.drf.OidcSessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["app.core.security.drf.IsAuthenticatedPrincipal"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "app.core.errors.handler.problem_exception_handler",
    "UNAUTHENTICATED_USER": None,
}

# OpenAPI 3 schema and Swagger UI (drf-spectacular), for administrators only like /v3/api-docs in JHipster.
# The UI assets come from drf-spectacular-sidecar: no CDN, so the Content-Security-Policy stays strict.
SPECTACULAR_SETTINGS = {
    "TITLE": PROJECT_NAME,
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SERVE_PERMISSIONS": ["app.core.security.drf.IsAdmin"],
    "SCHEMA_PATH_PREFIX": f"{APP_PATH}/api",
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
}

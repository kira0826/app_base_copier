from django.urls import URLPattern, URLResolver, include, path

from app.core.entities_registry import entity_urlpatterns
from app.core.spa.urls import api_fallback, spa_fallback
from config.settings import APP_PATH_PREFIX

app_patterns: list[URLPattern | URLResolver] = [
    path("management/", include("app.core.management.urls")),
    path("", include("app.core.security.urls")),
    path("api/", include("app.core.account.urls")),
    *entity_urlpatterns(),
    *api_fallback,  # must stay after every api/ route
    *spa_fallback,  # must stay last
]

urlpatterns = [
    path(APP_PATH_PREFIX, include(app_patterns)),
]

from django.urls import URLPattern, URLResolver, include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView
from health_check.views import HealthCheckView

from app.core.entities_registry import entity_urlpatterns
from app.core.spa.urls import api_fallback, spa_fallback
from config.settings import APP_PATH_PREFIX

# Public like the Actuator health. More checks (cache, storage, mail, DNS...) are listed in
# https://codingjoe.dev/django-health-check/ and are added to this list.
HEALTH_CHECKS = ["health_check.checks.Database"]

app_patterns: list[URLPattern | URLResolver] = [
    path("management/health", HealthCheckView.as_view(checks=HEALTH_CHECKS), name="management-health"),
    path("v3/api-docs", SpectacularAPIView.as_view(), name="openapi-schema"),
    # The split view loads its script from a URL: the Content-Security-Policy forbids inline scripts.
    path("swagger-ui", SpectacularSwaggerSplitView.as_view(url_name="openapi-schema"), name="swagger-ui"),
    path("", include("app.core.security.urls")),
    path("api/", include("app.core.account.urls")),
    *entity_urlpatterns(),
    *api_fallback,  # must stay after every api/ route
    *spa_fallback,  # must stay last
]

urlpatterns = [
    path(APP_PATH_PREFIX, include(app_patterns)),
]

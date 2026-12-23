from django.urls import URLPattern, URLResolver, include, path
from health_check.views import HealthCheckView

from app.core.entities_registry import entity_urlpatterns
from app.core.spa.urls import api_fallback, spa_fallback
from config.settings import APP_PATH_PREFIX

# Public like the Actuator health. More checks (cache, storage, mail, DNS...) are listed in
# https://codingjoe.dev/django-health-check/ and are added to this list.
HEALTH_CHECKS = ["health_check.checks.Database"]

app_patterns: list[URLPattern | URLResolver] = [
    path("management/health", HealthCheckView.as_view(checks=HEALTH_CHECKS), name="management-health"),
    path("", include("app.core.security.urls")),
    path("api/", include("app.core.account.urls")),
    *entity_urlpatterns(),
    *api_fallback,  # must stay after every api/ route
    *spa_fallback,  # must stay last
]

urlpatterns = [
    path(APP_PATH_PREFIX, include(app_patterns)),
]

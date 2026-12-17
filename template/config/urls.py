from django.urls import include, path

from config.settings import APP_PATH_PREFIX

app_patterns = [
    path("management/", include("app.core.management.urls")),
    path("", include("app.core.security.urls")),
    path("api/", include("app.core.account.urls")),
]

urlpatterns = [
    path(APP_PATH_PREFIX, include(app_patterns)),
]

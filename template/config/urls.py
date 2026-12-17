from django.urls import include, path

from config.settings import APP_PATH_PREFIX

app_patterns = [
    path("management/", include("app.core.management.urls")),
]

urlpatterns = [
    path(APP_PATH_PREFIX, include(app_patterns)),
]

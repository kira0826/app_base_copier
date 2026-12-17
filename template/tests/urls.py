"""Project URLs plus test-only routes (never part of config.urls)."""

from django.urls import path

from config.settings import APP_PATH_PREFIX
from config.urls import urlpatterns as project_urlpatterns
from tests.csrf_views import echo

urlpatterns = [
    path(APP_PATH_PREFIX + "api/test/echo", echo),
    *project_urlpatterns,
]

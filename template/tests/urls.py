"""Project URLs plus test-only routes (never part of config.urls)."""

from django.urls import path

from config.settings import APP_PATH_PREFIX
from config.urls import urlpatterns as project_urlpatterns
from tests import error_views
from tests.csrf_views import echo

urlpatterns = [
    path(APP_PATH_PREFIX + "api/test/echo", echo),
    path(APP_PATH_PREFIX + "api/test/sample", error_views.SampleView.as_view()),
    path(APP_PATH_PREFIX + "api/test/not-found", error_views.not_found),
    path(APP_PATH_PREFIX + "api/test/boom", error_views.boom),
    path(APP_PATH_PREFIX + "api/test/bad-alert", error_views.bad_alert),
    *project_urlpatterns,
]

from django.urls import URLPattern, path, re_path

from app.core.spa import views

api_fallback: list[URLPattern] = [path("api/<path:rest>", views.ApiNotFoundView.as_view(), name="api-not-found")]
spa_fallback: list[URLPattern] = [re_path(views.SPA_ROUTE, views.spa_index, name="spa-index")]

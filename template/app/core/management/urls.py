from django.urls import path

from app.core.management import views

urlpatterns = [
    path("health", views.health, name="management-health"),
]

from django.apps import AppConfig


class SecurityConfig(AppConfig):
    name = "app.core.security"
    label = "security"

    def ready(self) -> None:
        from app.core.security import openapi  # noqa: F401 (registers the OpenAPI security schemes)

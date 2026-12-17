from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    """Spring Boot Actuator-style health: public, same JSON shape the SPA reads."""
    return JsonResponse({"status": "UP"})

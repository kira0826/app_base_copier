from django.db import connection
from django.db.utils import DatabaseError
from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET


def _db_status() -> str:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM DUAL")
            cursor.fetchone()
    except DatabaseError:
        return "DOWN"
    return "UP"


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    """Spring Boot Actuator-style health: public, same JSON shape the SPA reads."""
    db = _db_status()
    status = "UP" if db == "UP" else "DOWN"
    return JsonResponse({"status": status, "components": {"db": {"status": db}}}, status=200 if status == "UP" else 503)

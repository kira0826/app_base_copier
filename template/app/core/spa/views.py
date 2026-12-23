"""SPA fallback like SpaWebFilter, plus the closed /api catch-all."""

from pathlib import Path

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.views.decorators.http import require_GET
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

# Paths under APP_PATH that are never rewritten to index.html (SpaWebFilter), plus any path with a dot.
EXCLUDED_PREFIXES = ("api", "management", "v3/api-docs", "login", "oauth2")
SPA_ROUTE = r"^(?!(?:api|management|v3/api-docs|login|oauth2)(?:/|$))[^.]*$"


@require_GET
def spa_index(request: HttpRequest) -> HttpResponse:
    index = Path(settings.STATIC_ROOT) / "index.html"
    if not index.is_file():
        raise Http404("SPA not built")
    response = HttpResponse(index.read_bytes(), content_type="text/html; charset=utf-8")
    response["Cache-Control"] = "no-cache"
    return response


@extend_schema(exclude=True)
class ApiNotFoundView(APIView):
    """Unknown /api routes: 401 without a session (like /api/** authenticated), problem 404 with one."""

    def get(self, request: Request, rest: str = "") -> Response:
        raise NotFound()

    post = put = patch = delete = get

"""Port of LogoutResource: global logout URL for the SPA, session invalidated."""

from urllib.parse import urlencode

from django.conf import settings
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.core.security.oidc import server_metadata
from app.core.security.tokens import load_tokens
from config.project import APP_PATH


def _post_logout_base(request: Request) -> str:
    """The Origin header only when allow-listed (SEC-06); SITE_URL otherwise."""
    origin = request.headers.get("Origin")
    allowed: list[str] = list(settings.ALLOWED_ORIGINS)
    return origin if origin and origin in allowed else str(settings.SITE_URL)


class LogoutView(APIView):
    def post(self, request: Request) -> Response:
        session = request._request.session
        tokens = load_tokens(session)
        end_session_endpoint = server_metadata().get("end_session_endpoint")
        logout_url = ""
        if end_session_endpoint:
            query = {"post_logout_redirect_uri": _post_logout_base(request) + APP_PATH}
            if tokens is not None and tokens.id_token:
                query = {"id_token_hint": tokens.id_token, **query}
            logout_url = f"{end_session_endpoint}?{urlencode(query)}"
        session.flush()
        return Response({"logoutUrl": logout_url})

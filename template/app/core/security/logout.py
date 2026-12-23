"""Port of LogoutResource: global logout URL for the SPA, session invalidated."""

import logging
from urllib.parse import urlencode

from django.conf import settings
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.core.security.oidc import server_metadata
from app.core.security.tokens import load_tokens
from config.project import APP_PATH

log = logging.getLogger(__name__)


def _post_logout_base(request: Request) -> str:
    """The Origin header only when allow-listed (SEC-06); SITE_URL otherwise."""
    origin = request.headers.get("Origin")
    allowed: list[str] = list(settings.ALLOWED_ORIGINS)
    return origin if origin and origin in allowed else str(settings.SITE_URL)


class LogoutView(APIView):
    @extend_schema(request=None, responses=inline_serializer("Logout", {"logoutUrl": serializers.CharField()}))
    def post(self, request: Request) -> Response:
        session = request._request.session
        tokens = load_tokens(session)
        # The local session ends first: an unreachable IdP must never keep the user logged in.
        session.flush()
        try:
            end_session_endpoint = server_metadata().get("end_session_endpoint")
        except Exception:  # noqa: BLE001 (any discovery failure means "no global logout")
            log.warning("OIDC discovery failed during logout; returning no logoutUrl", exc_info=True)
            end_session_endpoint = None
        logout_url = ""
        if end_session_endpoint:
            query = {"post_logout_redirect_uri": _post_logout_base(request) + APP_PATH}
            if tokens is not None and tokens.id_token:
                query = {"id_token_hint": tokens.id_token, **query}
            logout_url = f"{end_session_endpoint}?{urlencode(query)}"
        return Response({"logoutUrl": logout_url})

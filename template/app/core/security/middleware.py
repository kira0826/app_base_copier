"""Security headers and CSRF cookie, like JHipster SecurityConfiguration."""

import logging
import time
from collections.abc import Callable

from django.http import HttpRequest, HttpResponse
from django.middleware.csrf import get_token

from app.core.security.oidc import TokenRefreshError, refresh_tokens
from app.core.security.principal import principal_from_session
from app.core.security.tokens import is_expired, load_tokens, store_tokens

logger = logging.getLogger("app.core.security")

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; frame-src 'self' data:; script-src 'self' https://storage.googleapis.com "
    "'sha256-HPHceKxd1J5EoIoB242BVt+M8kF9qW+aTQJsa9Bwcr8='; style-src 'self' https://fonts.googleapis.com "
    "'unsafe-inline'; img-src 'self' data:; font-src 'self' https://fonts.gstatic.com data:"
)
PERMISSIONS_POLICY = (
    "camera=(), fullscreen=(self), geolocation=(), gyroscope=(), magnetometer=(), "
    "microphone=(), midi=(), payment=(), sync-xhr=()"
)


class SecurityHeadersMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        response.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        return response


class CsrfCookieMiddleware:
    """Always issue the XSRF-TOKEN cookie, like CookieCsrfTokenRepository + SpaCsrfTokenRequestHandler."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        get_token(request)
        return self.get_response(request)


class TokenRefreshMiddleware:
    """Refresh the access token of the session when it is about to expire (1 min skew).

    Like OAuth2RefreshTokensWebFilter: a failed refresh is logged and the request goes on
    with the current session (SEC-14). The token itself is never logged.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        self._refresh_if_needed(request)
        return self.get_response(request)

    def _refresh_if_needed(self, request: HttpRequest) -> None:
        principal = principal_from_session(request.session)
        tokens = load_tokens(request.session)
        if principal is None or tokens is None or not is_expired(tokens, int(time.time())):
            return
        try:
            store_tokens(request.session, refresh_tokens(tokens))
        except TokenRefreshError as exc:
            logger.warning("oidc token refresh failed: %s", exc, extra={"login": principal.login})

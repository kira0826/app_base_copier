"""Security headers and CSRF cookie, like JHipster SecurityConfiguration."""

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse
from django.middleware.csrf import get_token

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

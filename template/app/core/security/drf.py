"""DRF authentication and permissions. Every API view is closed unless it opts out explicitly."""

from typing import TYPE_CHECKING

from django.http import HttpRequest, HttpResponse
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from app.core.security.authorities import get_authorities_by_username
from app.core.security.constants import ADMIN
from app.core.security.jwt import decode_and_validate, roles_from_claims
from app.core.security.principal import AppPrincipal, principal_from_session
from app.core.security.tokens import load_tokens

if TYPE_CHECKING:  # rest_framework.views imports this module through api_settings
    from rest_framework.views import APIView

WWW_AUTHENTICATE = 'Bearer realm="api"'


class _CsrfCheck(CsrfViewMiddleware):
    def _reject(self, request: HttpRequest, reason: str) -> HttpResponse:
        return reason  # type: ignore[return-value]  # same trick as rest_framework.authentication.CSRFCheck


def _dummy_get_response(request: HttpRequest) -> HttpResponse:
    return HttpResponse()


class OidcSessionAuthentication(BaseAuthentication):
    """Principal from the server session created by the OIDC login. Enforces CSRF like SessionAuthentication."""

    def authenticate(self, request: Request) -> tuple[AppPrincipal, None] | None:
        session = request._request.session
        principal = principal_from_session(session)
        if principal is None or load_tokens(session) is None:
            return None
        self.enforce_csrf(request)
        return principal, None

    def enforce_csrf(self, request: Request) -> None:
        check = _CsrfCheck(_dummy_get_response)
        check.process_request(request._request)
        reason = check.process_view(request._request, None, (), {})  # type: ignore[arg-type]
        if reason:
            raise PermissionDenied(f"CSRF Failed: {reason}")

    def authenticate_header(self, request: Request) -> str:
        return WWW_AUTHENTICATE


class BearerJwtAuthentication(BaseAuthentication):
    """Resource server (Authorization: Bearer). Authorities = token roles + database (spec §6.4)."""

    def authenticate(self, request: Request) -> tuple[AppPrincipal, None] | None:
        header = request.headers.get("Authorization", "")
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer":
            return None
        if not token.strip():
            raise AuthenticationFailed("Invalid token")
        claims = decode_and_validate(token.strip())
        login = str(claims["sub"])
        claim_authorities = roles_from_claims(claims)
        principal = AppPrincipal(
            login=login,
            authorities=claim_authorities | get_authorities_by_username(login),
            claim_authorities=claim_authorities,
            attributes=dict(claims),
            via="jwt",
        )
        return principal, None

    def authenticate_header(self, request: Request) -> str:
        return WWW_AUTHENTICATE


class IsAuthenticatedPrincipal(BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:
        return isinstance(request.user, AppPrincipal)


def HasAnyAuthority(*authorities: str) -> type[BasePermission]:  # noqa: N802 (used like a class)
    """Permission class factory: authenticated and holding any of the authorities."""
    required = frozenset(authorities)

    class _HasAnyAuthority(BasePermission):
        def has_permission(self, request: Request, view: APIView) -> bool:
            user = request.user
            return isinstance(user, AppPrincipal) and not required.isdisjoint(user.authorities)

    _HasAnyAuthority.__name__ = "HasAnyAuthority(" + ",".join(sorted(required)) + ")"
    return _HasAnyAuthority


IsAdmin = HasAnyAuthority(ADMIN)

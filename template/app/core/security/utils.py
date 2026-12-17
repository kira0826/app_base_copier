"""Port of SecurityUtils.hasCurrentUserAnyOfAuthorities.

Inherited behavior kept on purpose (spec §6.4): with a JWT it only looks at the token claims,
with a session it looks at the database authorities.
"""

from django.http import HttpRequest
from rest_framework.request import Request

from app.core.security.principal import AppPrincipal


def current_principal(request: HttpRequest | Request) -> AppPrincipal | None:
    user = getattr(request, "user", None)
    return user if isinstance(user, AppPrincipal) else None


def has_current_user_any_of_authorities(request: HttpRequest | Request, *authorities: str) -> bool:
    principal = current_principal(request)
    if principal is None:
        return False
    granted = principal.claim_authorities if principal.via == "jwt" else principal.authorities
    return not granted.isdisjoint(authorities)

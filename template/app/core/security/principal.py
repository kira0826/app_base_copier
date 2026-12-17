"""The authenticated user, whether it came from the server session (BFF login) or a bearer JWT."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

from django.contrib.sessions.backends.base import SessionBase

SESSION_KEY = "principal"


@dataclass(frozen=True)
class AppPrincipal:
    login: str
    authorities: frozenset[str]
    claim_authorities: frozenset[str] = frozenset()
    attributes: Mapping[str, Any] = field(default_factory=dict)
    via: Literal["session", "jwt"] = "session"

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False


def save_principal(session: SessionBase, principal: AppPrincipal) -> None:
    session[SESSION_KEY] = {
        "login": principal.login,
        "authorities": sorted(principal.authorities),
        "attributes": dict(principal.attributes),
    }


def principal_from_session(session: SessionBase) -> AppPrincipal | None:
    data = session.get(SESSION_KEY)
    if not isinstance(data, dict) or not isinstance(data.get("login"), str):
        return None
    return AppPrincipal(
        login=data["login"],
        authorities=frozenset(data.get("authorities", [])),
        attributes=data.get("attributes", {}),
        via="session",
    )

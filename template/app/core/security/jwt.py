"""Resource server: bearer JWT validation like Spring's JwtDecoder + AudienceValidator."""

import time
from collections.abc import Mapping
from typing import Any

import requests
from django.conf import settings
from joserfc import jwt
from joserfc.errors import JoseError
from joserfc.jwk import KeySet
from rest_framework.exceptions import AuthenticationFailed

from app.core.security.oidc import server_metadata

ALGORITHMS = ["RS256", "RS384", "RS512", "ES256"]
DEFAULT_AUDIENCES = ("account", "api://default")  # same as JHipster's AudienceValidator
ROLE_CLAIMS = ("groups", "roles", "https://www.jhipster.tech/roles")
JWKS_TTL = 3600
CLOCK_SKEW = 60

_jwks: dict[str, tuple[float, KeySet]] = {}


def reset_jwks() -> None:
    _jwks.clear()


def _key_set() -> KeySet:
    uri = str(server_metadata()["jwks_uri"])
    cached = _jwks.get(uri)
    if cached is not None and time.monotonic() - cached[0] < JWKS_TTL:
        return cached[1]
    response = requests.get(uri, timeout=10)
    response.raise_for_status()
    key_set = KeySet.import_key_set(response.json())
    _jwks[uri] = (time.monotonic(), key_set)
    return key_set


def _audiences(claims: Mapping[str, Any]) -> set[str]:
    aud = claims.get("aud")
    if isinstance(aud, str):
        return {aud}
    if isinstance(aud, list):
        return {str(a) for a in aud}
    return set()


def decode_and_validate(token: str) -> Mapping[str, Any]:
    """Signature (JWKS), algorithm, issuer, audience and expiry. Any failure raises AuthenticationFailed."""
    try:
        decoded = jwt.decode(token, _key_set(), algorithms=ALGORITHMS)
        registry = jwt.JWTClaimsRegistry(
            leeway=CLOCK_SKEW,
            iss={"essential": True, "value": settings.OIDC_ISSUER_URI},
            exp={"essential": True},
            sub={"essential": True},
        )
        registry.validate(decoded.claims)
    except (JoseError, ValueError, KeyError, requests.RequestException) as exc:
        raise AuthenticationFailed("Invalid token") from exc
    claims: Mapping[str, Any] = decoded.claims
    allowed = set(getattr(settings, "JWT_AUDIENCES", DEFAULT_AUDIENCES))
    if not _audiences(claims) & allowed:
        raise AuthenticationFailed("Invalid token")
    return claims


def roles_from_claims(claims: Mapping[str, Any]) -> frozenset[str]:
    """First present claim among groups, roles, https://www.jhipster.tech/roles; only ROLE_ values."""
    for name in ROLE_CLAIMS:
        values = claims.get(name)
        if isinstance(values, list):
            return frozenset(str(v) for v in values if str(v).startswith("ROLE_"))
    return frozenset()

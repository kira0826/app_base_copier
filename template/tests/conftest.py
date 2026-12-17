from collections.abc import Iterator

import pytest
import responses

from app.core.security import authorities, jwt, oidc

ISSUER = "http://localhost:9080/realms/jhipster"
METADATA = {
    "issuer": ISSUER,
    "authorization_endpoint": f"{ISSUER}/protocol/openid-connect/auth",
    "token_endpoint": f"{ISSUER}/protocol/openid-connect/token",
    "userinfo_endpoint": f"{ISSUER}/protocol/openid-connect/userinfo",
    "jwks_uri": f"{ISSUER}/protocol/openid-connect/certs",
    "end_session_endpoint": f"{ISSUER}/protocol/openid-connect/logout",
    "id_token_signing_alg_values_supported": ["RS256"],
}


@pytest.fixture(autouse=True)
def _oidc_settings(settings: pytest.FixtureRequest) -> None:
    settings.OIDC_ISSUER_URI = ISSUER  # type: ignore[attr-defined]
    settings.OIDC_CLIENT_ID = "web_app"  # type: ignore[attr-defined]
    settings.SITE_URL = "http://localhost:8080"  # type: ignore[attr-defined]


@pytest.fixture(autouse=True)
def _test_urls(settings: pytest.FixtureRequest) -> None:
    settings.ROOT_URLCONF = "tests.urls"  # type: ignore[attr-defined]


@pytest.fixture(autouse=True)
def _clear_caches() -> None:
    authorities.clear_cache()
    oidc.reset_clients()
    jwt.reset_jwks()


@pytest.fixture
def idp() -> Iterator[responses.RequestsMock]:
    """Simulated identity provider metadata (discovery document)."""
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(f"{ISSUER}/.well-known/openid-configuration", json=METADATA)
        yield mock


@pytest.fixture
def idp_without_logout() -> Iterator[responses.RequestsMock]:
    metadata = {k: v for k, v in METADATA.items() if k != "end_session_endpoint"}
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(f"{ISSUER}/.well-known/openid-configuration", json=metadata)
        yield mock

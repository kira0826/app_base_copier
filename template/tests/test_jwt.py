import base64
import json
import time
from collections.abc import Iterator
from typing import Any

import pytest
import responses
from django.test import Client, RequestFactory
from joserfc import jwt
from joserfc.jwk import KeySet, RSAKey
from rest_framework.request import Request

from app.core.security.drf import BearerJwtAuthentication
from app.core.security.jwt import roles_from_claims
from app.core.security.utils import has_current_user_any_of_authorities
from config.project import APP_PATH
from tests.conftest import ISSUER, METADATA

KEY = RSAKey.generate_key(2048, parameters={"kid": "k1"})
OTHER_KEY = RSAKey.generate_key(2048, parameters={"kid": "k1"})


@pytest.fixture
def jwks(idp: responses.RequestsMock) -> Iterator[responses.RequestsMock]:
    idp.get(METADATA["jwks_uri"], json=KeySet([KEY]).as_dict(private=False))
    yield idp


def make_token(key: RSAKey = KEY, alg: str = "RS256", **overrides: Any) -> str:
    now = int(time.time())
    claims: dict[str, Any] = {"iss": ISSUER, "aud": ["account"], "sub": "admin", "iat": now, "exp": now + 300}
    claims.update(overrides)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode({"alg": alg, "kid": "k1"}, claims, key)


def account(client: Client, token: str) -> Any:
    return client.get(f"{APP_PATH}/api/account", HTTP_AUTHORIZATION=f"Bearer {token}")


@pytest.mark.django_db
def test_valid_jwt_account_merges_claims_and_db(client: Client, jwks: responses.RequestsMock) -> None:
    response = account(client, make_token(roles=["ROLE_EXTRA", "OTRO"]))
    assert response.status_code == 200
    assert response.json()["authorities"] == ["ROLE_ADMIN", "ROLE_EXTRA", "ROLE_USER"]


@pytest.mark.django_db
def test_api_default_audience_is_accepted(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(aud="api://default")).status_code == 200


@pytest.mark.django_db
def test_wrong_audience_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(aud=["other"])).status_code == 401


@pytest.mark.django_db
def test_missing_audience_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(aud=None)).status_code == 401


@pytest.mark.django_db
def test_expired_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(exp=int(time.time()) - 3600)).status_code == 401


@pytest.mark.django_db
def test_bad_signature_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(key=OTHER_KEY)).status_code == 401


@pytest.mark.django_db
def test_alg_none_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    def b64(data: dict[str, Any]) -> str:
        return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()

    now = int(time.time())
    claims = {"iss": ISSUER, "aud": ["account"], "sub": "admin", "exp": now + 300}
    token = f"{b64({'alg': 'none', 'kid': 'k1'})}.{b64(claims)}."
    assert account(client, token).status_code == 401


@pytest.mark.django_db
def test_wrong_issuer_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, make_token(iss="http://evil/realms/jhipster")).status_code == 401


@pytest.mark.django_db
def test_garbage_token_is_401(client: Client, jwks: responses.RequestsMock) -> None:
    assert account(client, "x.y.z").status_code == 401


@pytest.mark.django_db
def test_utils_jwt_uses_claims_only(rf: RequestFactory, jwks: responses.RequestsMock) -> None:
    request = Request(rf.get("/", HTTP_AUTHORIZATION=f"Bearer {make_token(roles=['ROLE_EXTRA'])}"))
    result = BearerJwtAuthentication().authenticate(request)
    assert result is not None
    request.user = result[0]
    assert "ROLE_ADMIN" in result[0].authorities
    assert has_current_user_any_of_authorities(request, "ROLE_ADMIN") is False
    assert has_current_user_any_of_authorities(request, "ROLE_EXTRA") is True


def test_groups_claim_takes_precedence() -> None:
    assert roles_from_claims({"groups": ["ROLE_A"], "roles": ["ROLE_B"]}) == {"ROLE_A"}
    assert roles_from_claims({"roles": ["ROLE_B", "X"]}) == {"ROLE_B"}
    assert roles_from_claims({"https://www.jhipster.tech/roles": ["ROLE_C"]}) == {"ROLE_C"}
    assert roles_from_claims({}) == frozenset()


@pytest.mark.django_db
def test_audiences_are_configurable(client: Client, jwks: responses.RequestsMock, settings: Any) -> None:
    settings.JWT_AUDIENCES = ["web_app"]
    assert account(client, make_token(aud=["account"])).status_code == 401
    assert account(client, make_token(aud=["web_app"])).status_code == 200

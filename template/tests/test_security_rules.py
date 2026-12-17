import re

import pytest
from django.test import Client, RequestFactory
from django.urls import URLPattern, URLResolver, get_resolver

from app.core.security.principal import AppPrincipal
from app.core.security.utils import has_current_user_any_of_authorities
from config.project import APP_PATH
from config.settings import APP_PATH_PREFIX
from tests.support import login_session

CSP = (
    "default-src 'self'; frame-src 'self' data:; script-src 'self' https://storage.googleapis.com "
    "'sha256-HPHceKxd1J5EoIoB242BVt+M8kF9qW+aTQJsa9Bwcr8='; style-src 'self' https://fonts.googleapis.com "
    "'unsafe-inline'; img-src 'self' data:; font-src 'self' https://fonts.gstatic.com data:"
)
PERMISSIONS_POLICY = (
    "camera=(), fullscreen=(self), geolocation=(), gyroscope=(), magnetometer=(), "
    "microphone=(), midi=(), payment=(), sync-xhr=()"
)
PUBLIC_API = {"api/authenticate", "api/auth-info"}


@pytest.mark.django_db
def test_post_without_csrf_is_rejected() -> None:
    client = Client(enforce_csrf_checks=True)
    login_session(client, "admin")
    url = f"{APP_PATH}/api/test/echo"
    assert client.post(url, {}, content_type="application/json").status_code == 403

    client.get(f"{APP_PATH}/api/account")  # the response sets the XSRF-TOKEN cookie
    token = client.cookies["XSRF-TOKEN"]
    assert token["path"] == APP_PATH
    assert not token["httponly"]
    response = client.post(url, {}, content_type="application/json", HTTP_X_XSRF_TOKEN=token.value)
    assert response.status_code == 200


@pytest.mark.django_db
def test_security_headers_present(client: Client) -> None:
    response = client.get(f"{APP_PATH}/api/auth-info")
    assert response["Content-Security-Policy"] == CSP
    assert response["Permissions-Policy"] == PERMISSIONS_POLICY
    assert response["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response["X-Frame-Options"] == "SAMEORIGIN"


def _routes(patterns: list[URLPattern | URLResolver], prefix: str = "") -> list[str]:
    routes: list[str] = []
    for pattern in patterns:
        route = prefix + str(pattern.pattern)
        if isinstance(pattern, URLResolver):
            routes += _routes(pattern.url_patterns, route)
        else:
            routes.append(route)
    return routes


def _sample(route: str) -> str:
    route = re.sub(r"<int:[^>]+>", "1", route)
    route = re.sub(r"<[^>]+>", "x", route)
    return route.lstrip("^").rstrip("$")


@pytest.mark.django_db
def test_every_api_route_is_closed_by_default(client: Client) -> None:
    api_routes = [r for r in _routes(get_resolver().url_patterns) if r.startswith(APP_PATH_PREFIX + "api/")]
    assert api_routes, "no api routes found"
    for route in api_routes:
        relative = route.removeprefix(APP_PATH_PREFIX)
        if relative in PUBLIC_API:
            continue
        url = "/" + _sample(route)
        # A closed DRF view answers 401 to every method (permissions run before method dispatch),
        # so 405 would reveal a view that is open for some other method.
        for method in ("get", "post", "put", "patch", "delete"):
            status = getattr(client, method)(url).status_code
            assert status == 401, f"{method.upper()} {route} answered {status} without a session"


def test_utils_session_uses_db_authorities(rf: RequestFactory) -> None:
    request = rf.get("/")
    request.user = AppPrincipal(  # type: ignore[assignment]
        login="admin", authorities=frozenset({"ROLE_USER", "ROLE_ADMIN"}), claim_authorities=frozenset(), via="session"
    )
    assert has_current_user_any_of_authorities(request, "ROLE_ADMIN") is True
    assert has_current_user_any_of_authorities(request, "ROLE_OTHER") is False


def test_utils_jwt_uses_claims_only(rf: RequestFactory) -> None:
    request = rf.get("/")
    request.user = AppPrincipal(  # type: ignore[assignment]
        login="svc",
        authorities=frozenset({"ROLE_USER", "ROLE_ADMIN"}),
        claim_authorities=frozenset({"ROLE_X"}),
        via="jwt",
    )
    assert has_current_user_any_of_authorities(request, "ROLE_ADMIN") is False
    assert has_current_user_any_of_authorities(request, "ROLE_X") is True

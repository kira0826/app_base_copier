"""OIDC Authorization Code login (BFF), like Spring Security oauth2Login with registration "oidc".

Authorities on this path come from the database only (UserServiceImpl), never from token claims.
"""

from collections.abc import Mapping
from functools import lru_cache
from typing import Any

from authlib.common.errors import AuthlibBaseError
from authlib.integrations.django_client import DjangoOAuth2App, OAuth
from django.conf import settings
from django.http import HttpRequest, HttpResponse, HttpResponseBase, HttpResponseRedirect
from django.views.decorators.http import require_GET

from app.core.security.authorities import get_authorities_by_username
from app.core.security.principal import AppPrincipal, save_principal
from app.core.security.tokens import TokenSet, store_tokens
from config.project import APP_PATH

CALLBACK_PATH = "/login/oauth2/code/oidc"


@lru_cache(maxsize=4)
def _client(issuer: str, client_id: str, client_secret: str, use_pkce: bool) -> DjangoOAuth2App:
    client_kwargs: dict[str, str] = {"scope": "openid"}
    if use_pkce:
        client_kwargs["code_challenge_method"] = "S256"
    oauth = OAuth()
    oauth.register(
        name="oidc",
        client_id=client_id,
        client_secret=client_secret,
        server_metadata_url=f"{issuer}/.well-known/openid-configuration",
        client_kwargs=client_kwargs,
    )
    client: DjangoOAuth2App = oauth.create_client("oidc")
    return client


def oidc_client() -> DjangoOAuth2App:
    return _client(
        settings.OIDC_ISSUER_URI,
        settings.OIDC_CLIENT_ID,
        settings.OIDC_CLIENT_SECRET,
        bool(getattr(settings, "OIDC_USE_PKCE", True)),
    )


def redirect_uri() -> str:
    return f"{settings.SITE_URL}{APP_PATH}{CALLBACK_PATH}"


def complete_login(request: HttpRequest, token: Mapping[str, Any]) -> AppPrincipal:
    request.session.cycle_key()  # session fixation
    userinfo = dict(token.get("userinfo") or {})
    login = str(userinfo["sub"])
    principal = AppPrincipal(
        login=login,
        authorities=get_authorities_by_username(login),
        attributes=userinfo,
        via="session",
    )
    save_principal(request.session, principal)
    store_tokens(
        request.session,
        TokenSet(
            access_token=str(token["access_token"]),
            refresh_token=token.get("refresh_token"),
            id_token=token.get("id_token"),
            expires_at=int(token.get("expires_at") or 0),
        ),
    )
    return principal


@require_GET
def authorize(request: HttpRequest) -> HttpResponseBase:
    response: HttpResponseBase = oidc_client().authorize_redirect(request, redirect_uri())
    return response


@require_GET
def callback(request: HttpRequest) -> HttpResponseBase:
    try:
        token = oidc_client().authorize_access_token(request)
    except AuthlibBaseError:
        return HttpResponse("Login failed", status=401, content_type="text/plain")
    complete_login(request, token)
    return HttpResponseRedirect(f"{APP_PATH}/")

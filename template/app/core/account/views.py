"""Port of AccountResource and AuthInfoResource (same JSON contract the SPA reads)."""

import base64
from typing import Any

from django.conf import settings
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.core.banner.services import find_code_by_id_card, find_full_name_by_id_card, find_photo_by_id_card
from app.core.security.principal import AppPrincipal
from app.core.text import normalize_name

DEFAULT_LANGUAGE = "es"

# Shapes for the OpenAPI schema only: the views build these bodies by hand.
ACCOUNT_SCHEMA = inline_serializer(
    "Account",
    {
        "login": serializers.CharField(),
        "code": serializers.CharField(allow_null=True),
        "fullName": serializers.CharField(allow_null=True),
        "photo": serializers.CharField(allow_null=True, help_text="Base64"),
        "authorities": serializers.ListField(child=serializers.CharField()),
        "activated": serializers.BooleanField(),
        "langKey": serializers.CharField(),
    },
)
AUTH_INFO_SCHEMA = inline_serializer(
    "AuthInfo", {"issuer": serializers.CharField(), "clientId": serializers.CharField()}
)


def user_vm(principal: AppPrincipal) -> dict[str, Any]:
    photo = find_photo_by_id_card(principal.login)
    return {
        "login": principal.login,
        "code": find_code_by_id_card(principal.login),
        "fullName": normalize_name(find_full_name_by_id_card(principal.login)),
        "photo": base64.b64encode(photo).decode() if photo is not None else None,
        "authorities": sorted(principal.authorities),
        "activated": True,
        "langKey": principal.attributes.get("langKey") or DEFAULT_LANGUAGE,
    }


class AccountView(APIView):
    @extend_schema(responses=ACCOUNT_SCHEMA)
    def get(self, request: Request) -> Response:
        assert isinstance(request.user, AppPrincipal)  # noqa: S101 (guaranteed by IsAuthenticatedPrincipal)
        return Response(user_vm(request.user))


class AuthenticateView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={204: None, 401: None})
    def get(self, request: Request) -> Response:
        return Response(status=204 if isinstance(request.user, AppPrincipal) else 401)


class AuthInfoView(APIView):
    permission_classes = [AllowAny]
    authentication_classes: list[type] = []

    @extend_schema(responses=AUTH_INFO_SCHEMA)
    def get(self, request: Request) -> Response:
        return Response({"issuer": settings.OIDC_ISSUER_URI, "clientId": settings.OIDC_CLIENT_ID})

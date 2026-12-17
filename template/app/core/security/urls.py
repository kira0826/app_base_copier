from django.urls import path

from app.core.security import oidc

urlpatterns = [
    path("oauth2/authorization/oidc", oidc.authorize, name="oidc-authorize"),
    path("login/oauth2/code/oidc", oidc.callback, name="oidc-callback"),
]

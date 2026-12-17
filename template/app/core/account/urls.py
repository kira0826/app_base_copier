from django.urls import path

from app.core.account import views
from app.core.security.logout import LogoutView

urlpatterns = [
    path("account", views.AccountView.as_view(), name="account"),
    path("authenticate", views.AuthenticateView.as_view(), name="authenticate"),
    path("logout", LogoutView.as_view(), name="logout"),
    path("auth-info", views.AuthInfoView.as_view(), name="auth-info"),
]

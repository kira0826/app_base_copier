from django.urls import path

from app.core.account import views

urlpatterns = [
    path("account", views.AccountView.as_view(), name="account"),
    path("authenticate", views.AuthenticateView.as_view(), name="authenticate"),
    path("auth-info", views.AuthInfoView.as_view(), name="auth-info"),
]

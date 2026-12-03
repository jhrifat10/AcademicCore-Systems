from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .profile_views import ChangePasswordView, ProfileView
from .views import (
    CurrentUserView, EmailTokenObtainPairView,
    PasswordResetRequestView, PasswordResetConfirmView,
)

app_name = "accounts"

urlpatterns = [
    path("token/", EmailTokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("password/change/", ChangePasswordView.as_view(), name="password-change"),
    path("password/reset/request/", PasswordResetRequestView.as_view(), name="password-reset-request"),
    path("password/reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
]

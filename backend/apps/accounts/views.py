from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import User
from .serializers import CurrentUserSerializer, EmailTokenObtainPairSerializer
from rest_framework.generics import RetrieveAPIView
from rest_framework_simplejwt.views import TokenObtainPairView


class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "login"


class CurrentUserView(RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CurrentUserSerializer

    def get_object(self):
        return self.request.user


class PasswordResetRequestView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "password_reset"

    def post(self, request):
        email = serializers.EmailField().run_validation(request.data.get("email", ""))
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            frontend_url = getattr(settings, "FRONTEND_BASE_URL", "https://academiccore-systems-frontend.onrender.com").rstrip("/")
            reset_url = f"{frontend_url}/reset-password.html?uid={uid}&token={token}"
            send_mail(
                subject="Reset your AcademicCore password",
                message=f"Use this link to reset your password. The link expires after a limited time:\n\n{reset_url}\n\nIf you did not request this, ignore this email.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        return Response({
            "detail": "If an active account exists for that email, password reset instructions have been sent."
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "password_reset_confirm"

    def post(self, request):
        uid = request.data.get("uid", "")
        token = request.data.get("token", "")
        password = request.data.get("new_password", "")
        confirmation = request.data.get("confirm_password", "")
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"detail": "This password reset link is invalid or expired."}, status=400)
        if not token or not default_token_generator.check_token(user, token):
            return Response({"detail": "This password reset link is invalid or expired."}, status=400)
        if password != confirmation:
            return Response({"confirm_password": ["The passwords do not match."]}, status=400)
        try:
            validate_password(password, user=user)
        except Exception as exc:
            if hasattr(exc, "messages"):
                return Response({"new_password": exc.messages}, status=400)
            raise
        user.set_password(password)
        user.save(update_fields=["password"])
        return Response({"detail": "Password reset successfully. You can now sign in."}, status=200)

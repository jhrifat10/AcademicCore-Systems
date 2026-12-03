from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import RetrieveUpdateAPIView

from .profile_serializers import ProfileSerializer


class ProfileView(RetrieveUpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ProfileSerializer
    http_method_names = ("get", "patch", "head", "options")

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        current_password = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        confirm_password = request.data.get("confirm_password", "")

        if not all((current_password, new_password, confirm_password)):
            raise serializers.ValidationError(
                {"detail": "Current password, new password and confirmation are required."}
            )
        if not request.user.check_password(current_password):
            raise serializers.ValidationError(
                {"current_password": "Your current password is incorrect."}
            )
        if new_password != confirm_password:
            raise serializers.ValidationError(
                {"confirm_password": "The new passwords do not match."}
            )
        try:
            validate_password(new_password, user=request.user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)})

        with transaction.atomic():
            user = request.user
            user.set_password(new_password)
            user.save(update_fields=("password",))

        return Response(
            {"detail": "Password changed successfully. Please sign in again."},
            status=status.HTTP_200_OK,
        )

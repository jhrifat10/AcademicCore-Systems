from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    """Authenticate users by email without case-sensitive matching."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        email = username or kwargs.get(UserModel.USERNAME_FIELD)

        if not email or password is None:
            return None

        user = UserModel._default_manager.filter(email__iexact=email).order_by("pk").first()
        if user is None:
            # Preserve a password-hashing workload for unknown email addresses.
            UserModel().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user

        return None

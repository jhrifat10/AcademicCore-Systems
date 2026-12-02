from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.accounts.models import User
class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN)

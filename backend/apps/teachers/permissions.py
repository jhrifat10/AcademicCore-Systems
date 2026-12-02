from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.accounts.models import User

class TeacherRecordPermission(BasePermission):
    """Admins manage teacher records; teachers read only their own record."""
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return True
        return request.method in SAFE_METHODS and user.role == User.Role.TEACHER
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return True
        return request.method in SAFE_METHODS and user.role == User.Role.TEACHER and obj.user_id == user.id

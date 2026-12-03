from rest_framework.permissions import BasePermission

from .models import User


class RolePermission(BasePermission):
    """Base permission for allowing access to selected account roles."""

    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        # Django superusers always retain administrative access.
        if user.is_superuser:
            return True

        return getattr(user, "role", None) in self.allowed_roles


class IsSuperAdmin(RolePermission):
    allowed_roles = (User.Role.SUPER_ADMIN,)


class IsAdminOrSuperAdmin(RolePermission):
    allowed_roles = (User.Role.ADMIN, User.Role.SUPER_ADMIN)


class IsTeacher(RolePermission):
    allowed_roles = (User.Role.TEACHER,)


class IsStudent(RolePermission):
    allowed_roles = (User.Role.STUDENT,)


class IsAccountant(RolePermission):
    allowed_roles = (User.Role.ACCOUNTANT,)


class IsSchoolStaff(RolePermission):
    """Allow school administrators, teachers, and accountants."""

    allowed_roles = (
        User.Role.ADMIN,
        User.Role.SUPER_ADMIN,
        User.Role.TEACHER,
        User.Role.ACCOUNTANT,
    )

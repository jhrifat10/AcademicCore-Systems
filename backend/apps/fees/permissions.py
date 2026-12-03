from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import User


STAFF_ROLES = (User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.ACCOUNTANT)


class FeeStructurePermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return user.is_superuser or user.role in (
                User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.ACCOUNTANT,
                User.Role.TEACHER, User.Role.STUDENT,
            )
        return user.is_superuser or user.role in STAFF_ROLES


class InvoicePermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return user.is_superuser or user.role in STAFF_ROLES + (User.Role.STUDENT,)
        return user.is_superuser or user.role in STAFF_ROLES

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role in STAFF_ROLES:
            return True
        if request.method in SAFE_METHODS and user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return bool(student and obj.student_id == student.id)
        return False


class PaymentPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return user.is_superuser or user.role in STAFF_ROLES + (User.Role.STUDENT,)
        return user.is_superuser or user.role in STAFF_ROLES

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role in STAFF_ROLES:
            return True
        if request.method in SAFE_METHODS and user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return bool(student and obj.invoice.student_id == student.id)
        return False

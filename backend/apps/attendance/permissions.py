from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import User


class AttendanceAccessPermission(BasePermission):
    """Admins manage all attendance; teachers manage assigned sections; students read their own."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return user.is_superuser or user.role in (
                User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.TEACHER, User.Role.STUDENT,
            )
        return user.is_superuser or user.role in (
            User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.TEACHER,
        )

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return True
        if user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            return bool(teacher and obj.section.class_teacher_id == teacher.id)
        if request.method in SAFE_METHODS and user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return bool(student and obj.student_id == student.id)
        return False

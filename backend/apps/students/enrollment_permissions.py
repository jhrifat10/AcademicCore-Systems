from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import User


class StudentEnrollmentPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return True
        return request.method in SAFE_METHODS and user.role in (User.Role.TEACHER, User.Role.STUDENT)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return True
        if request.method not in SAFE_METHODS:
            return False
        if user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return bool(student and obj.student_id == student.id)
        if user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            return bool(teacher and obj.section.class_teacher_id == teacher.id)
        return False

from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import User


ADMIN_ROLES = (User.Role.ADMIN, User.Role.SUPER_ADMIN)


def is_admin(user):
    return bool(user and user.is_authenticated and (user.is_superuser or user.role in ADMIN_ROLES))


def teaches_subject(user, subject):
    teacher = getattr(user, "teacher_record", None)
    return bool(teacher and subject.teachers.filter(pk=teacher.pk).exists())


class ExamPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.method in SAFE_METHODS or is_admin(request.user)
        ))


class ExamSubjectPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.method in SAFE_METHODS or is_admin(request.user)
        ))


class ExamResultPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return is_admin(user) or user.role in (User.Role.TEACHER, User.Role.STUDENT)
        if request.method == "DELETE":
            return is_admin(user)
        return is_admin(user) or user.role == User.Role.TEACHER

    def has_object_permission(self, request, view, obj):
        user = request.user
        if is_admin(user):
            return True
        if request.method in SAFE_METHODS and user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return bool(student and obj.student_id == student.pk)
        if user.role == User.Role.TEACHER:
            return teaches_subject(user, obj.exam_subject.subject)
        return False


class ExamReportPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (
            is_admin(user) or user.role == User.Role.TEACHER
        ))

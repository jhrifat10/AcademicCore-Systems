from rest_framework import generics

from apps.accounts.models import User
from .models import StudentEnrollment
from .enrollment_permissions import StudentEnrollmentPermission
from .enrollment_serializers import StudentEnrollmentSerializer


class StudentEnrollmentListCreateView(generics.ListCreateAPIView):
    serializer_class = StudentEnrollmentSerializer
    permission_classes = (StudentEnrollmentPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = StudentEnrollment.objects.select_related(
            "student__user", "academic_year", "section__school_class", "section__class_teacher",
        )
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            pass
        elif user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            queryset = queryset.filter(student=student) if student else queryset.none()
        elif user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            queryset = queryset.filter(section__class_teacher=teacher) if teacher else queryset.none()
        else:
            queryset = queryset.none()
        for param in ("student", "academic_year", "section", "status"):
            value = self.request.query_params.get(param)
            if value and (param != "student" or user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN)):
                queryset = queryset.filter(**{param: value})
        return queryset


class StudentEnrollmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = StudentEnrollmentSerializer
    permission_classes = (StudentEnrollmentPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = StudentEnrollment.objects.select_related(
            "student__user", "academic_year", "section__school_class", "section__class_teacher",
        )
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return queryset
        if user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return queryset.filter(student=student) if student else queryset.none()
        if user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            return queryset.filter(section__class_teacher=teacher) if teacher else queryset.none()
        return queryset.none()

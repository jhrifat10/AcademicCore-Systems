from django.db.models import Q
from rest_framework import generics

from apps.accounts.models import User
from .models import Attendance
from .permissions import AttendanceAccessPermission
from .serializers import AttendanceSerializer


class AttendanceListCreateView(generics.ListCreateAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = (AttendanceAccessPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = Attendance.objects.select_related(
            "student__user", "section__school_class", "section__academic_year", "section__class_teacher",
            "marked_by",
        )
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            pass
        elif user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            queryset = queryset.filter(section__class_teacher=teacher) if teacher else queryset.none()
        elif user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            queryset = queryset.filter(student=student) if student else queryset.none()
        else:
            queryset = queryset.none()

        section_id = self.request.query_params.get("section")
        date_value = self.request.query_params.get("date")
        student_id = self.request.query_params.get("student")
        if section_id:
            queryset = queryset.filter(section_id=section_id)
        if date_value:
            queryset = queryset.filter(attendance_date=date_value)
        if student_id and (user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN)):
            queryset = queryset.filter(student_id=student_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(marked_by=self.request.user)


class AttendanceDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = (AttendanceAccessPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = Attendance.objects.select_related(
            "student__user", "section__school_class", "section__academic_year",
            "section__class_teacher", "marked_by",
        )
        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return queryset
        if user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            return queryset.filter(section__class_teacher=teacher) if teacher else queryset.none()
        if user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return queryset.filter(student=student) if student else queryset.none()
        return queryset.none()

    def perform_update(self, serializer):
        serializer.save(marked_by=self.request.user)

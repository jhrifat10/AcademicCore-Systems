from django.db.models import Q
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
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
            if not section_id.isdigit() or int(section_id) < 1:
                raise ValidationError({"section": "Provide a valid positive section ID."})
            queryset = queryset.filter(section_id=int(section_id))
        if date_value:
            parsed_date = parse_date(date_value)
            if not parsed_date:
                raise ValidationError({"date": "Provide a valid date in YYYY-MM-DD format."})
            queryset = queryset.filter(attendance_date=parsed_date)
        if student_id and (user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN)):
            if not student_id.isdigit() or int(student_id) < 1:
                raise ValidationError({"student": "Provide a valid positive student ID."})
            queryset = queryset.filter(student_id=int(student_id))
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

from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academics.models import Section


class AttendanceReportView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        user = request.user
        if not (user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN, User.Role.TEACHER)):
            return Response({"detail": "You do not have permission to view attendance reports."}, status=403)

        report_date = parse_date(request.query_params.get("date", ""))
        if not report_date:
            return Response({"date": "Provide a valid date in YYYY-MM-DD format."}, status=400)

        section_id = request.query_params.get("section")
        if not section_id:
            return Response({"section": "This query parameter is required."}, status=400)

        sections = Section.objects.select_related("class_teacher", "school_class", "academic_year")
        if user.role == User.Role.TEACHER and not user.is_superuser:
            teacher = getattr(user, "teacher_record", None)
            sections = sections.filter(class_teacher=teacher) if teacher else sections.none()
        if not section_id.isdigit() or int(section_id) < 1:
            return Response({"section": "Provide a valid positive section ID."}, status=400)
        section = get_object_or_404(sections, pk=int(section_id))

        records = Attendance.objects.filter(section=section, attendance_date=report_date)
        summary = {
            "date": report_date.isoformat(),
            "section_id": section.id,
            "section": str(section),
            "total": records.count(),
            "present": records.filter(status=Attendance.Status.PRESENT).count(),
            "absent": records.filter(status=Attendance.Status.ABSENT).count(),
            "late": records.filter(status=Attendance.Status.LATE).count(),
            "excused": records.filter(status=Attendance.Status.EXCUSED).count(),
        }
        return Response(summary)

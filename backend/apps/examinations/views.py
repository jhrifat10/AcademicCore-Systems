from decimal import Decimal

from django.db.models import Avg, Count, Max, Min, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.students.models import StudentEnrollment
from rest_framework.permissions import IsAuthenticated
from .models import Exam, ExamSubject, ExamResult
from .permissions import (
    ExamPermission, ExamSubjectPermission, ExamResultPermission,
    ExamReportPermission, is_admin, teaches_subject,
)
from .serializers import ExamSerializer, ExamSubjectSerializer, ExamResultSerializer


class ExamResultStudentLookupView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        exam_subject_id = request.query_params.get("exam_subject")
        if not exam_subject_id:
            return Response({"exam_subject": "This query parameter is required."}, status=400)
        exam_subject = get_object_or_404(
            ExamSubject.objects.select_related("exam", "subject"),
            pk=exam_subject_id,
        )
        user = request.user
        if not is_admin(user) and not teaches_subject(user, exam_subject.subject):
            raise PermissionDenied("You can only view students for subjects assigned to your teacher profile.")
        enrollments = StudentEnrollment.objects.filter(
            academic_year=exam_subject.exam.academic_year,
            section__school_class=exam_subject.exam.school_class,
            status=StudentEnrollment.Status.ACTIVE,
            student__status="active",
        ).select_related("student__user").order_by("student__admission_number")
        return Response([
            {
                "id": item.student_id,
                "student_name": item.student.student_name or (item.student.user.full_name if item.student.user else ""),
                "admission_number": item.student.admission_number,
                "roll_number": item.roll_number,
                "section": item.section.name,
            }
            for item in enrollments
        ])


class ExamListCreateView(generics.ListCreateAPIView):
    serializer_class = ExamSerializer
    permission_classes = (ExamPermission,)

    def get_queryset(self):
        queryset = Exam.objects.select_related("academic_year", "school_class", "created_by")
        for param in ("academic_year", "school_class", "exam_type", "status"):
            value = self.request.query_params.get(param)
            if value:
                queryset = queryset.filter(**{param: value})
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ExamDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExamSerializer
    permission_classes = (ExamPermission,)
    queryset = Exam.objects.select_related("academic_year", "school_class", "created_by")


class ExamSubjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ExamSubjectSerializer
    permission_classes = (ExamSubjectPermission,)

    def get_queryset(self):
        queryset = ExamSubject.objects.select_related("exam", "exam__school_class", "subject")
        exam_id = self.request.query_params.get("exam")
        subject_id = self.request.query_params.get("subject")
        if exam_id:
            queryset = queryset.filter(exam_id=exam_id)
        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        return queryset


class ExamSubjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExamSubjectSerializer
    permission_classes = (ExamSubjectPermission,)
    queryset = ExamSubject.objects.select_related("exam", "exam__school_class", "subject")


class ExamResultListCreateView(generics.ListCreateAPIView):
    serializer_class = ExamResultSerializer
    permission_classes = (ExamResultPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = ExamResult.objects.select_related(
            "student__user", "exam_subject__exam", "exam_subject__subject", "entered_by",
        )
        if is_admin(user):
            pass
        elif user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            queryset = queryset.filter(
                student=student,
                exam_subject__exam__results_published=True,
            ) if student else queryset.none()
        elif user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            queryset = queryset.filter(exam_subject__subject__teachers=teacher) if teacher else queryset.none()
        for param in ("student", "exam_subject"):
            value = self.request.query_params.get(param)
            if value and (param != "student" or is_admin(user)):
                queryset = queryset.filter(**{param: value})
        exam_id = self.request.query_params.get("exam")
        if exam_id:
            queryset = queryset.filter(exam_subject__exam_id=exam_id)
        return queryset.distinct()

    def perform_create(self, serializer):
        user = self.request.user
        exam_subject = serializer.validated_data["exam_subject"]
        if not is_admin(user) and not teaches_subject(user, exam_subject.subject):
            raise PermissionDenied("Teachers can enter marks only for subjects assigned to their teacher profile.")
        serializer.save(entered_by=user)


class ExamResultDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExamResultSerializer
    permission_classes = (ExamResultPermission,)

    def get_queryset(self):
        user = self.request.user
        queryset = ExamResult.objects.select_related(
            "student__user", "exam_subject__exam", "exam_subject__subject", "entered_by",
        )
        if is_admin(user):
            return queryset
        if user.role == User.Role.STUDENT:
            student = getattr(user, "student_record", None)
            return queryset.filter(student=student, exam_subject__exam__results_published=True) if student else queryset.none()
        if user.role == User.Role.TEACHER:
            teacher = getattr(user, "teacher_record", None)
            return queryset.filter(exam_subject__subject__teachers=teacher) if teacher else queryset.none()
        return queryset.none()


class ExamReportView(APIView):
    permission_classes = (ExamReportPermission,)

    def get(self, request, exam_id):
        exam = get_object_or_404(Exam.objects.prefetch_related("exam_subjects__results"), pk=exam_id)
        user = request.user
        subjects = exam.exam_subjects.all()
        if not is_admin(user):
            teacher = getattr(user, "teacher_record", None)
            subjects = subjects.filter(subject__teachers=teacher) if teacher else subjects.none()
        report = []
        for item in subjects.select_related("subject"):
            stats = item.results.aggregate(
                total_students=Count("id"),
                average_marks=Avg("marks_obtained"),
                highest_marks=Max("marks_obtained"),
                lowest_marks=Min("marks_obtained"),
                passed=Count("id", filter=Q(marks_obtained__gte=item.pass_marks)),
            )
            total = stats["total_students"] or 0
            report.append({
                "exam_subject_id": item.id,
                "subject": item.subject.name,
                "max_marks": item.max_marks,
                "pass_marks": item.pass_marks,
                "total_students": total,
                "passed": stats["passed"] or 0,
                "failed": total - (stats["passed"] or 0),
                "average_marks": stats["average_marks"] or Decimal("0.00"),
                "highest_marks": stats["highest_marks"],
                "lowest_marks": stats["lowest_marks"],
            })
        return Response({"exam_id": exam.id, "exam_name": exam.name, "subjects": report})

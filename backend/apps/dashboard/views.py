from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.academics.models import SchoolClass, Section
from apps.attendance.models import Attendance
from apps.examinations.models import Exam, ExamResult
from apps.fees.models import FeeInvoice, FeePayment
from apps.students.models import Student, StudentEnrollment
from apps.teachers.models import Teacher


class DashboardSummaryView(APIView):
    """Return read-only, role-scoped dashboard metrics from live database records."""

    permission_classes = (IsAuthenticated,)

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        month_start = today.replace(day=1)

        if user.is_superuser or user.role in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            return Response(self._school_summary(today, month_start))
        if user.role == User.Role.ACCOUNTANT:
            return Response(self._finance_summary(today, month_start))
        if user.role == User.Role.TEACHER:
            return Response(self._teacher_summary(user, today))
        if user.role == User.Role.STUDENT:
            return Response(self._student_summary(user, today, month_start))
        return Response({"detail": "Your role does not have dashboard access."}, status=403)

    @staticmethod
    def _attendance_summary(queryset):
        values = queryset.aggregate(
            total=Count("id"),
            present=Count("id", filter=Q(status=Attendance.Status.PRESENT)),
            absent=Count("id", filter=Q(status=Attendance.Status.ABSENT)),
            late=Count("id", filter=Q(status=Attendance.Status.LATE)),
            excused=Count("id", filter=Q(status=Attendance.Status.EXCUSED)),
        )
        total = values["total"] or 0
        values["attendance_rate"] = round(
            ((values["present"] + values["late"]) / total) * 100, 2
        ) if total else 0
        return values

    @staticmethod
    def _with_invoice_balances(invoices):
        payment_totals = FeePayment.objects.filter(
            invoice_id=OuterRef("pk"),
        ).order_by().values("invoice_id").annotate(
            total=Sum("amount"),
        ).values("total")
        return invoices.annotate(
            paid_total=Coalesce(
                Subquery(payment_totals, output_field=DecimalField(max_digits=12, decimal_places=2)),
                Value(Decimal("0.00")),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        ).annotate(
            balance=ExpressionWrapper(
                F("amount_due") - F("paid_total"),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )

    @staticmethod
    def _finance_totals(today, month_start, invoices=None):
        payment_queryset = FeePayment.objects.filter(
            paid_at__date__gte=month_start, paid_at__date__lte=today,
        )
        invoice_queryset = invoices if invoices is not None else FeeInvoice.objects.all()
        balances = DashboardSummaryView._with_invoice_balances(invoice_queryset)
        return {
            "collected_this_month": payment_queryset.aggregate(
                total=Sum("amount")
            )["total"] or Decimal("0.00"),
            "payments_this_month": payment_queryset.count(),
            "outstanding_balance": balances.filter(
                balance__gt=0
            ).aggregate(total=Sum("balance"))["total"] or Decimal("0.00"),
            "unpaid_invoice_count": balances.filter(balance__gt=0).count(),
        }

    @staticmethod
    def _upcoming_exams(today, school_classes=None, limit=5):
        queryset = Exam.objects.filter(
            status=Exam.Status.SCHEDULED,
            end_date__gte=today,
        ).select_related("school_class", "academic_year").order_by("start_date", "name")
        if school_classes is not None:
            queryset = queryset.filter(school_class__in=school_classes)
        return [
            {
                "id": exam.id,
                "name": exam.name,
                "exam_type": exam.exam_type,
                "school_class": exam.school_class.name,
                "academic_year": exam.academic_year.name,
                "start_date": exam.start_date,
                "end_date": exam.end_date,
                "status": exam.status,
            }
            for exam in queryset[:limit]
        ]

    def _school_summary(self, today, month_start):
        attendance = self._attendance_summary(
            Attendance.objects.filter(attendance_date=today)
        )
        return {
            "role": "admin",
            "generated_at": timezone.now(),
            "overview": {
                "total_students": Student.objects.filter(status=Student.Status.ACTIVE).count(),
                "total_teachers": Teacher.objects.filter(
                    employment_status=Teacher.EmploymentStatus.ACTIVE
                ).count(),
                "total_classes": SchoolClass.objects.filter(is_active=True).count(),
                "total_sections": Section.objects.filter(is_active=True).count(),
            },
            "attendance_today": attendance,
            "finance": self._finance_totals(today, month_start),
            "upcoming_exams": self._upcoming_exams(today),
        }

    def _finance_summary(self, today, month_start):
        return {
            "role": "accountant",
            "generated_at": timezone.now(),
            "finance": self._finance_totals(today, month_start),
            "overview": {
                "active_students": Student.objects.filter(status=Student.Status.ACTIVE).count(),
                "active_fee_structures": self._active_fee_structures_count(),
            },
        }

    @staticmethod
    def _active_fee_structures_count():
        from apps.fees.models import FeeStructure
        return FeeStructure.objects.filter(is_active=True).count()

    def _teacher_summary(self, user, today):
        teacher = getattr(user, "teacher_record", None)
        if not teacher:
            return {
                "role": "teacher",
                "generated_at": timezone.now(),
                "overview": {"assigned_sections": 0, "enrolled_students": 0, "assigned_subjects": 0},
                "attendance_today": self._attendance_summary(Attendance.objects.none()),
                "upcoming_exams": [],
            }
        section_ids = Section.objects.filter(
            class_teacher=teacher, is_active=True,
        ).values_list("id", flat=True)
        class_ids = Section.objects.filter(
            class_teacher=teacher, is_active=True,
        ).values_list("school_class_id", flat=True)
        attendance = self._attendance_summary(
            Attendance.objects.filter(section_id__in=section_ids, attendance_date=today)
        )
        return {
            "role": "teacher",
            "generated_at": timezone.now(),
            "overview": {
                "assigned_sections": Section.objects.filter(class_teacher=teacher, is_active=True).count(),
                "enrolled_students": StudentEnrollment.objects.filter(
                    section__class_teacher=teacher, status=StudentEnrollment.Status.ACTIVE,
                ).count(),
                "assigned_subjects": teacher.subjects.filter(is_active=True).count(),
            },
            "attendance_today": attendance,
            "upcoming_exams": self._upcoming_exams(today, school_classes=class_ids),
        }

    def _student_summary(self, user, today, month_start):
        student = getattr(user, "student_record", None)
        if not student:
            return {
                "role": "student",
                "generated_at": timezone.now(),
                "profile": None,
                "attendance_this_month": self._attendance_summary(Attendance.objects.none()),
                "fees": {"invoice_count": 0, "outstanding_balance": Decimal("0.00")},
                "recent_results": [],
                "upcoming_exams": [],
            }
        enrollment = StudentEnrollment.objects.filter(
            student=student, status=StudentEnrollment.Status.ACTIVE,
        ).select_related("academic_year", "section__school_class").order_by(
            "-academic_year__start_date"
        ).first()
        attendance = self._attendance_summary(
            Attendance.objects.filter(
                student=student, attendance_date__gte=month_start, attendance_date__lte=today,
            )
        )
        invoices = FeeInvoice.objects.filter(student=student)
        fee_balances = self._with_invoice_balances(invoices)
        recent_results = ExamResult.objects.filter(
            student=student, exam_subject__exam__results_published=True,
        ).select_related(
            "exam_subject__exam", "exam_subject__subject",
        ).order_by("-created_at")[:5]
        return {
            "role": "student",
            "generated_at": timezone.now(),
            "profile": {
                "admission_number": student.admission_number,
                "status": student.status,
                "class": enrollment.section.school_class.name if enrollment else None,
                "section": enrollment.section.name if enrollment else None,
                "roll_number": enrollment.roll_number if enrollment else None,
                "academic_year": enrollment.academic_year.name if enrollment else None,
            },
            "attendance_this_month": attendance,
            "fees": {
                "invoice_count": invoices.count(),
                "outstanding_balance": fee_balances.filter(
                    balance__gt=0
                ).aggregate(total=Sum("balance"))["total"] or Decimal("0.00"),
            },
            "recent_results": [
                {
                    "exam": result.exam_subject.exam.name,
                    "subject": result.exam_subject.subject.name,
                    "marks_obtained": result.marks_obtained,
                    "max_marks": result.exam_subject.max_marks,
                    "grade": result.grade,
                    "grade_point": result.grade_point,
                    "is_passed": result.is_passed,
                }
                for result in recent_results
            ],
            "upcoming_exams": self._upcoming_exams(
                today,
                school_classes=[enrollment.section.school_class_id] if enrollment else [],
            ),
        }

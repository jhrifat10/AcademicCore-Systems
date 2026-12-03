from datetime import date, timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.academics.models import AcademicYear, SchoolClass, Section, Subject
from apps.attendance.models import Attendance
from apps.examinations.models import Exam, ExamResult, ExamSubject
from apps.fees.models import FeeInvoice, FeePayment, FeeStructure
from apps.students.models import Student, StudentEnrollment
from apps.teachers.models import Teacher


class DashboardSummaryApiTests(APITestCase):
    def setUp(self):
        self.url = reverse("dashboard:summary")
        self.today = timezone.localdate()
        self.year = AcademicYear.objects.create(
            name=f"Dashboard {self.today.year}",
            start_date=date(self.today.year, 1, 1),
            end_date=date(self.today.year, 12, 31),
            is_current=True,
        )
        self.school_class = SchoolClass.objects.create(name="Dashboard Class", code="dashboard-class")
        self.admin = User.objects.create_user(
            email="dashboard-admin@example.com", password="StrongPass123!", role=User.Role.ADMIN,
        )
        self.accountant = User.objects.create_user(
            email="dashboard-accountant@example.com", password="StrongPass123!", role=User.Role.ACCOUNTANT,
        )
        self.teacher_user = User.objects.create_user(
            email="dashboard-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER,
        )
        self.student_user = User.objects.create_user(
            email="dashboard-student@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        self.teacher = Teacher.objects.create(user=self.teacher_user, employee_id="DASH-T-001")
        self.student = Student.objects.create(user=self.student_user, admission_number="DASH-S-001")
        self.section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="A", capacity=30, class_teacher=self.teacher,
        )
        StudentEnrollment.objects.create(
            student=self.student, academic_year=self.year, section=self.section, roll_number=1,
        )
        self.subject = Subject.objects.create(name="Dashboard Mathematics", code="DASH-MATH")
        self.subject.classes.add(self.school_class)
        self.subject.teachers.add(self.teacher)

    def test_dashboard_requires_authentication(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_admin_receives_live_school_overview(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "admin")
        self.assertEqual(response.data["overview"]["total_students"], 1)
        self.assertEqual(response.data["overview"]["total_teachers"], 1)
        self.assertEqual(response.data["overview"]["total_classes"], 1)
        self.assertEqual(response.data["overview"]["total_sections"], 1)

    def test_teacher_receives_only_assigned_section_metrics(self):
        other_teacher_user = User.objects.create_user(
            email="dashboard-other-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER,
        )
        other_teacher = Teacher.objects.create(user=other_teacher_user, employee_id="DASH-T-002")
        other_section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="B", capacity=30, class_teacher=other_teacher,
        )
        other_student_user = User.objects.create_user(
            email="dashboard-other-student@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        other_student = Student.objects.create(user=other_student_user, admission_number="DASH-S-002")
        StudentEnrollment.objects.create(
            student=other_student, academic_year=self.year, section=other_section, roll_number=1,
        )
        Attendance.objects.create(
            student=self.student, section=self.section,
            attendance_date=self.today, status=Attendance.Status.PRESENT,
        )
        Attendance.objects.create(
            student=other_student, section=other_section,
            attendance_date=self.today, status=Attendance.Status.ABSENT,
        )
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["overview"]["assigned_sections"], 1)
        self.assertEqual(response.data["overview"]["enrolled_students"], 1)
        self.assertEqual(response.data["attendance_today"]["total"], 1)
        self.assertEqual(response.data["attendance_today"]["present"], 1)

    def test_student_receives_own_profile_and_financial_summary(self):
        structure = FeeStructure.objects.create(
            title="Monthly Fee", fee_type=FeeStructure.FeeType.MONTHLY,
            school_class=self.school_class, academic_year=self.year,
            amount=Decimal("1000.00"), due_day=10,
        )
        invoice = FeeInvoice.objects.create(
            student=self.student, fee_structure=structure,
            billing_month=self.today.replace(day=1), amount_due=Decimal("1000.00"),
            due_date=self.today + timedelta(days=7),
        )
        FeePayment.objects.create(invoice=invoice, amount=Decimal("250.00"))
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["profile"]["admission_number"], self.student.admission_number)
        self.assertEqual(response.data["profile"]["roll_number"], 1)
        self.assertEqual(response.data["fees"]["outstanding_balance"], Decimal("750.00"))

    def test_student_dashboard_hides_unpublished_results_until_published(self):
        exam = Exam.objects.create(
            name="Dashboard Test Exam", academic_year=self.year, school_class=self.school_class,
            start_date=self.today, end_date=self.today,
        )
        exam_subject = ExamSubject.objects.create(
            exam=exam, subject=self.subject, exam_date=self.today,
            max_marks=Decimal("100"), pass_marks=Decimal("40"),
        )
        ExamResult.objects.create(exam_subject=exam_subject, student=self.student, marks_obtained=Decimal("80"))
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recent_results"], [])
        exam.results_published = True
        exam.save(update_fields=["results_published"])
        response = self.client.get(self.url)
        self.assertEqual(len(response.data["recent_results"]), 1)

    def test_accountant_receives_finance_metrics(self):
        structure = FeeStructure.objects.create(
            title="Monthly Fee", fee_type=FeeStructure.FeeType.MONTHLY,
            school_class=self.school_class, academic_year=self.year,
            amount=Decimal("1000.00"), due_day=10,
        )
        invoice = FeeInvoice.objects.create(
            student=self.student, fee_structure=structure,
            billing_month=self.today.replace(day=1), amount_due=Decimal("1000.00"),
            due_date=self.today + timedelta(days=7),
        )
        FeePayment.objects.create(invoice=invoice, amount=Decimal("400.00"))
        self.client.force_authenticate(self.accountant)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "accountant")
        self.assertEqual(response.data["finance"]["collected_this_month"], Decimal("400.00"))
        self.assertEqual(response.data["finance"]["outstanding_balance"], Decimal("600.00"))

    def test_unknown_role_is_forbidden(self):
        user = User.objects.create_user(
            email="dashboard-unknown@example.com", password="StrongPass123!", role="unknown",
        )
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get(self.url).status_code, 403)

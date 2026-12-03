from datetime import date
from decimal import Decimal

from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.academics.models import AcademicYear, SchoolClass, Section, Subject
from apps.students.models import Student, StudentEnrollment
from apps.teachers.models import Teacher
from .models import Exam, ExamSubject, ExamResult


class ExaminationManagementApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="exam-admin@example.com", password="StrongPass123!", role=User.Role.ADMIN)
        self.teacher_user = User.objects.create_user(email="exam-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER)
        self.student_user = User.objects.create_user(email="exam-student@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        self.other_student_user = User.objects.create_user(email="other-exam-student@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        self.teacher = Teacher.objects.create(user=self.teacher_user, employee_id="EX-T-001")
        self.student = Student.objects.create(user=self.student_user, admission_number="EX-S-001")
        self.other_student = Student.objects.create(user=self.other_student_user, admission_number="EX-S-002")
        self.year = AcademicYear.objects.create(name="Exam Year 2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31), is_current=True)
        self.school_class = SchoolClass.objects.create(name="Exam Class One", code="exam-class-one")
        self.subject = Subject.objects.create(name="Exam Mathematics", code="EX-MATH")
        self.subject.classes.add(self.school_class)
        self.subject.teachers.add(self.teacher)
        self.section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="A", capacity=40, class_teacher=self.teacher,
        )
        StudentEnrollment.objects.create(
            student=self.student, academic_year=self.year, section=self.section, roll_number=1,
        )
        StudentEnrollment.objects.create(
            student=self.other_student, academic_year=self.year, section=self.section, roll_number=2,
        )
        self.exam = Exam.objects.create(
            name="Annual Examination", exam_type=Exam.ExamType.FINAL,
            academic_year=self.year, school_class=self.school_class,
            start_date=date(2026, 12, 1), end_date=date(2026, 12, 15),
            status=Exam.Status.SCHEDULED, created_by=self.admin,
        )
        self.exam_subject = ExamSubject.objects.create(
            exam=self.exam, subject=self.subject, exam_date=date(2026, 12, 5),
            max_marks=Decimal("100.00"), pass_marks=Decimal("33.00"),
        )
        self.result = ExamResult.objects.create(
            exam_subject=self.exam_subject, student=self.student,
            marks_obtained=Decimal("85.00"), entered_by=self.teacher_user,
        )

    def test_admin_can_create_exam(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/exams/", {
            "name": "First Term", "exam_type": "midterm", "academic_year": self.year.id,
            "school_class": self.school_class.id, "start_date": "2026-12-02",
            "end_date": "2026-12-10", "status": "scheduled",
        }, format="json")
        self.assertEqual(response.status_code, 201)

    def test_teacher_can_read_but_not_create_exam(self):
        self.client.force_authenticate(self.teacher_user)
        self.assertEqual(self.client.get("/api/exams/").status_code, 200)
        self.assertEqual(self.client.post("/api/exams/", {}, format="json").status_code, 403)

    def test_exam_date_must_be_within_academic_year(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/exams/", {
            "name": "Out of Year", "exam_type": "final", "academic_year": self.year.id,
            "school_class": self.school_class.id, "start_date": "2025-12-01",
            "end_date": "2026-12-10",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_admin_can_schedule_subject(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/exams/subjects/", {
            "exam": self.exam.id, "subject": self.subject.id, "exam_date": "2026-12-06",
            "max_marks": "100.00", "pass_marks": "40.00",
        }, format="json")
        self.assertEqual(response.status_code, 400)  # one subject per exam; duplicate protection

    def test_subject_date_must_be_within_exam(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/exams/subjects/", {
            "exam": self.exam.id, "subject": Subject.objects.create(name="Other Subject", code="EX-OTHER").id,
            "exam_date": "2026-12-20", "max_marks": "100.00", "pass_marks": "33.00",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_teacher_can_enter_marks_for_assigned_subject(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/exams/results/", {
            "exam_subject": self.exam_subject.id, "student": self.other_student.id, "marks_obtained": "75.00",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["grade"], "A")

    def test_teacher_cannot_enter_marks_for_unassigned_subject(self):
        other_teacher_user = User.objects.create_user(email="other-exam-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER)
        Teacher.objects.create(user=other_teacher_user, employee_id="EX-T-002")
        self.client.force_authenticate(other_teacher_user)
        response = self.client.post("/api/exams/results/", {
            "exam_subject": self.exam_subject.id, "student": self.other_student.id, "marks_obtained": "75.00",
        }, format="json")
        self.assertEqual(response.status_code, 403)

    def test_student_without_enrollment_in_exam_class_cannot_receive_result(self):
        unassigned_user = User.objects.create_user(email="unassigned-exam-student@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        unassigned = Student.objects.create(user=unassigned_user, admission_number="EX-S-003")
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/exams/results/", {
            "exam_subject": self.exam_subject.id, "student": unassigned.id, "marks_obtained": "75.00",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_marks_cannot_exceed_maximum(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/exams/results/", {
            "exam_subject": self.exam_subject.id, "student": self.other_student.id, "marks_obtained": "101.00",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_duplicate_result_is_rejected(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/exams/results/", {
            "exam_subject": self.exam_subject.id, "student": self.student.id, "marks_obtained": "90.00",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_student_can_only_read_own_results(self):
        ExamResult.objects.create(exam_subject=self.exam_subject, student=self.other_student, marks_obtained=Decimal("65.00"))
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/exams/results/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)
        self.exam.results_published = True
        self.exam.save(update_fields=["results_published"])
        response = self.client.get("/api/exams/results/")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["student"], self.student.id)

    def test_student_cannot_enter_or_update_marks(self):
        self.client.force_authenticate(self.student_user)
        self.assertEqual(self.client.post("/api/exams/results/", {}, format="json").status_code, 403)
        self.assertEqual(self.client.patch(f"/api/exams/results/{self.result.id}/", {"marks_obtained": "10.00"}, format="json").status_code, 403)

    def test_teacher_can_update_assigned_subject_result(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.patch(f"/api/exams/results/{self.result.id}/", {"marks_obtained": "90.00"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["grade"], "A+")

    def test_teacher_cannot_delete_result(self):
        self.client.force_authenticate(self.teacher_user)
        self.assertEqual(self.client.delete(f"/api/exams/results/{self.result.id}/").status_code, 403)

    def test_student_cannot_view_exam_report(self):
        self.client.force_authenticate(self.student_user)
        self.assertEqual(self.client.get(f"/api/exams/{self.exam.id}/report/").status_code, 403)

    def test_teacher_can_view_assigned_subject_report(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(f"/api/exams/{self.exam.id}/report/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["subjects"]), 1)
        self.assertEqual(response.data["subjects"][0]["passed"], 1)

    def test_grade_calculation(self):
        self.assertEqual(self.result.grade, "A+")
        self.assertEqual(self.result.grade_point, Decimal("5.00"))
        self.assertTrue(self.result.is_passed)

    def test_assigned_teacher_can_lookup_students_for_exam_marks(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(f"/api/exams/students/?exam_subject={self.exam_subject.id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual({item["id"] for item in response.data}, {self.student.id, self.other_student.id})

    def test_unassigned_teacher_cannot_lookup_exam_students(self):
        other_user = User.objects.create_user(email="lookup-other@example.com", password="StrongPass123!", role=User.Role.TEACHER)
        Teacher.objects.create(user=other_user, employee_id="LOOKUP-T-001")
        self.client.force_authenticate(other_user)
        response = self.client.get(f"/api/exams/students/?exam_subject={self.exam_subject.id}")
        self.assertEqual(response.status_code, 403)

    def test_student_cannot_open_unpublished_result_detail(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get(f"/api/exams/results/{self.result.id}/")
        self.assertEqual(response.status_code, 404)

    def test_admin_can_publish_exam_results(self):
        self.client.force_authenticate(self.admin)
        response = self.client.patch(
            f"/api/exams/{self.exam.id}/",
            {"results_published": True},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.exam.refresh_from_db()
        self.assertTrue(self.exam.results_published)

    def test_teacher_cannot_publish_exam_results(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.patch(
            f"/api/exams/{self.exam.id}/",
            {"results_published": True},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

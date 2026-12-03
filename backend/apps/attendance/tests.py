from datetime import date

from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.academics.models import AcademicYear, SchoolClass, Section
from apps.students.models import Student, StudentEnrollment
from apps.teachers.models import Teacher
from .models import Attendance


class AttendanceApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@example.com", password="StrongPass123!", role=User.Role.ADMIN,
        )
        self.teacher_user = User.objects.create_user(
            email="teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER,
        )
        self.student_user = User.objects.create_user(
            email="student@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        self.teacher = Teacher.objects.create(user=self.teacher_user, employee_id="T-001")
        self.student = Student.objects.create(user=self.student_user, admission_number="S-001")
        self.year = AcademicYear.objects.create(
            name="2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31),
            is_current=True,
        )
        self.school_class = SchoolClass.objects.create(name="Class One", code="class-one")
        self.section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="A", class_teacher=self.teacher, capacity=30,
        )
        StudentEnrollment.objects.create(
            student=self.student, academic_year=self.year, section=self.section, roll_number=1,
        )
        self.payload = {
            "student": self.student.id,
            "section": self.section.id,
            "attendance_date": "2026-12-01",
            "status": "present",
        }

    def test_assigned_teacher_can_mark_attendance(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/attendance/", self.payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Attendance.objects.get().marked_by, self.teacher_user)

    def test_student_can_only_read_own_attendance(self):
        Attendance.objects.create(
            student=self.student, section=self.section,
            attendance_date=date(2026, 12, 1), status=Attendance.Status.PRESENT,
        )
        self.client.force_authenticate(self.student_user)
        response = self.client.get("/api/attendance/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["student"], self.student.id)

    def test_student_cannot_create_attendance(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.post("/api/attendance/", self.payload, format="json")
        self.assertEqual(response.status_code, 403)

    def test_admin_can_list_all_attendance(self):
        Attendance.objects.create(
            student=self.student, section=self.section,
            attendance_date=date(2026, 12, 1), status=Attendance.Status.PRESENT,
        )
        self.client.force_authenticate(self.admin)
        response = self.client.get("/api/attendance/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

    def test_teacher_cannot_mark_unassigned_section(self):
        other_user = User.objects.create_user(
            email="other.teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER,
        )
        other_teacher = Teacher.objects.create(user=other_user, employee_id="T-002")
        other_section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="B", class_teacher=other_teacher, capacity=25,
        )
        payload = {**self.payload, "section": other_section.id}
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post("/api/attendance/", payload, format="json")
        self.assertEqual(response.status_code, 400)

    def test_teacher_can_get_daily_attendance_report_for_assigned_section(self):
        Attendance.objects.create(
            student=self.student, section=self.section,
            attendance_date=date(2026, 12, 1), status=Attendance.Status.PRESENT,
        )
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(
            f"/api/attendance/report/?date=2026-12-01&section={self.section.id}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total"], 1)
        self.assertEqual(response.data["present"], 1)

    def test_teacher_cannot_view_unassigned_section_report(self):
        other_user = User.objects.create_user(
            email="other.teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER,
        )
        other_teacher = Teacher.objects.create(user=other_user, employee_id="T-003")
        other_section = Section.objects.create(
            school_class=self.school_class, academic_year=self.year,
            name="C", class_teacher=other_teacher, capacity=25,
        )
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(
            f"/api/attendance/report/?date=2026-12-01&section={other_section.id}"
        )
        self.assertEqual(response.status_code, 404)

    def test_teacher_cannot_mark_attendance_for_student_not_enrolled_in_section(self):
        unassigned_user = User.objects.create_user(
            email="not-enrolled@example.com", password="StrongPass123!", role=User.Role.STUDENT,
        )
        unassigned_student = Student.objects.create(user=unassigned_user, admission_number="S-UNENROLLED")
        self.client.force_authenticate(self.teacher_user)
        response = self.client.post(
            "/api/attendance/",
            {**self.payload, "student": unassigned_student.id},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("student", response.data)

    def test_invalid_attendance_filters_return_400_instead_of_500(self):
        self.client.force_authenticate(self.admin)
        for query in ("?section=abc", "?date=abc", "?student=abc"):
            with self.subTest(query=query):
                response = self.client.get("/api/attendance/" + query)
                self.assertEqual(response.status_code, 400)

    def test_invalid_section_id_in_attendance_report_returns_400(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get("/api/attendance/report/?date=2026-12-01&section=abc")
        self.assertEqual(response.status_code, 400)

from datetime import date
from django.urls import reverse
from apps.attendance.models import Attendance
from rest_framework import status
from rest_framework.test import APITestCase
from apps.accounts.models import User
from apps.academics.models import AcademicYear, SchoolClass, Section
from apps.teachers.models import Teacher
from .models import Student, StudentEnrollment

class StudentApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@example.com", password="Test-password-123", role=User.Role.ADMIN)
        self.teacher = User.objects.create_user(email="teacher@example.com", password="Test-password-123", role=User.Role.TEACHER)
        self.student_user = User.objects.create_user(email="student@example.com", password="Test-password-123", role=User.Role.STUDENT)
        self.other_student_user = User.objects.create_user(email="other@example.com", password="Test-password-123", role=User.Role.STUDENT)
        self.student = Student.objects.create(user=self.student_user, admission_number="AC-1001")
        self.other_student = Student.objects.create(user=self.other_student_user, admission_number="AC-1002")
        self.list_url = reverse("students:student-list")

    def test_admin_can_create_student(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, {"admission_number": "AC-1003"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_teacher_can_read_students_but_cannot_create(self):
        self.client.force_authenticate(self.teacher)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_200_OK)
        response = self.client.post(self.list_url, {"admission_number": "AC-1004"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_can_only_list_and_retrieve_own_record(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["admission_number"], self.student.admission_number)
        own = self.client.get(reverse("students:student-detail", args=[self.student.id]))
        other = self.client.get(reverse("students:student-detail", args=[self.other_student.id]))
        self.assertEqual(own.status_code, status.HTTP_200_OK)
        self.assertEqual(other.status_code, status.HTTP_404_NOT_FOUND)

    def test_student_cannot_modify_own_record(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.patch(reverse("students:student-detail", args=[self.student.id]), {"guardian_name": "Changed"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_linked_user_must_have_student_role(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, {"admission_number": "AC-1005", "user": self.teacher.id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class StudentEnrollmentApiTests(APITestCase):
    def setUp(self):
        from datetime import date
        self.admin = User.objects.create_user(email="enrollment-admin@example.com", password="StrongPass123!", role=User.Role.ADMIN)
        self.student_user = User.objects.create_user(email="enrollment-student@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        self.other_user = User.objects.create_user(email="enrollment-other@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        self.teacher_user = User.objects.create_user(email="enrollment-teacher@example.com", password="StrongPass123!", role=User.Role.TEACHER)
        self.teacher = Teacher.objects.create(user=self.teacher_user, employee_id="ENR-T-001")
        self.student = Student.objects.create(user=self.student_user, admission_number="ENR-S-001")
        self.other_student = Student.objects.create(user=self.other_user, admission_number="ENR-S-002")
        self.year = AcademicYear.objects.create(name="Enrollment Year 2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31))
        self.school_class = SchoolClass.objects.create(name="Enrollment Class", code="enrollment-class")
        self.section = Section.objects.create(school_class=self.school_class, academic_year=self.year, name="A", capacity=2, class_teacher=self.teacher)
        self.url = reverse("students:student-enrollment-list")

    def test_admin_can_enroll_student(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.url, {
            "student": self.student.id, "academic_year": self.year.id,
            "section": self.section.id, "roll_number": 1,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_can_only_view_own_enrollment(self):
        StudentEnrollment.objects.create(student=self.student, academic_year=self.year, section=self.section, roll_number=1)
        StudentEnrollment.objects.create(student=self.other_student, academic_year=self.year, section=self.section, roll_number=2)
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["student"], self.student.id)

    def test_student_cannot_create_enrollment(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.post(self.url, {
            "student": self.student.id, "academic_year": self.year.id,
            "section": self.section.id, "roll_number": 1,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_enrollment_academic_year_must_match_section(self):
        from datetime import date
        other_year = AcademicYear.objects.create(name="Enrollment Year 2025", start_date=date(2025, 1, 1), end_date=date(2025, 12, 31))
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.url, {
            "student": self.student.id, "academic_year": other_year.id,
            "section": self.section.id, "roll_number": 1,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_section_capacity_is_enforced(self):
        StudentEnrollment.objects.create(student=self.student, academic_year=self.year, section=self.section, roll_number=1)
        StudentEnrollment.objects.create(student=self.other_student, academic_year=self.year, section=self.section, roll_number=2)
        extra_user = User.objects.create_user(email="enrollment-extra@example.com", password="StrongPass123!", role=User.Role.STUDENT)
        extra_student = Student.objects.create(user=extra_user, admission_number="ENR-S-003")
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.url, {
            "student": extra_student.id, "academic_year": self.year.id,
            "section": self.section.id, "roll_number": 3,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_with_protected_attendance_returns_clear_delete_error(self):
        year = AcademicYear.objects.create(
            name="Delete Test Year", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31),
        )
        school_class = SchoolClass.objects.create(name="Delete Test Class", code="delete-test-class")
        section = Section.objects.create(school_class=school_class, academic_year=year, name="A")
        Attendance.objects.create(
            student=self.student, section=section, attendance_date=date(2026, 6, 1),
            status=Attendance.Status.PRESENT,
        )
        self.client.force_authenticate(self.admin)
        response = self.client.delete(reverse("students:student-detail", args=[self.student.id]))
        self.assertEqual(response.status_code, 400)
        self.assertIn("mark the student inactive", str(response.data).lower())

    def test_student_list_supports_page_number_pagination(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.list_url + "?page=1")
        self.assertEqual(response.status_code, 200)
        self.assertIn("results", response.data)

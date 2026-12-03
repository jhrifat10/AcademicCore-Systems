from datetime import date

from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from apps.accounts.models import User
from .models import AcademicYear, SchoolClass


class AcademicYearTests(APITestCase):
    def test_only_one_year_can_be_current(self):
        AcademicYear.objects.create(
            name="2025-2026", start_date=date(2025, 1, 1),
            end_date=date(2025, 12, 31), is_current=True,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            AcademicYear.objects.create(
                name="2026-2027", start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 31), is_current=True,
            )


class AcademicApiPermissionTests(APITestCase):
    def setUp(self):
        SchoolClass.objects.create(name="Class One", code="class-one")
        self.student = User.objects.create_user(
            email="student@example.com", password="StrongPass123!",
            role=User.Role.STUDENT,
        )
        self.admin = User.objects.create_user(
            email="admin@example.com", password="StrongPass123!",
            role=User.Role.ADMIN,
        )

    def test_student_can_read_class_list(self):
        self.client.force_authenticate(self.student)
        response = self.client.get("/api/academics/classes/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_student_cannot_create_class(self):
        self.client.force_authenticate(self.student)
        response = self.client.post(
            "/api/academics/classes/",
            {"name": "Class Two", "code": "class-two"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_class(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            "/api/academics/classes/",
            {"name": "Class Two", "code": "class-two"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_academic_year_end_must_be_after_start(self):
        admin = User.objects.create_user(
            email="year-admin@example.com", password="StrongPass123!", role=User.Role.ADMIN,
        )
        self.client.force_authenticate(admin)
        response = self.client.post("/api/academics/years/", {
            "name": "Invalid Year", "start_date": "2026-12-31",
            "end_date": "2026-01-01", "is_current": False,
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("end_date", response.data)

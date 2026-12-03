from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.accounts.models import User
from .models import Teacher

class TeacherApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@example.com", password="Test-password-123", role=User.Role.ADMIN)
        self.teacher_user = User.objects.create_user(email="teacher@example.com", password="Test-password-123", role=User.Role.TEACHER)
        self.other_teacher_user = User.objects.create_user(email="other-teacher@example.com", password="Test-password-123", role=User.Role.TEACHER)
        self.teacher = Teacher.objects.create(user=self.teacher_user, employee_id="T-1001", designation="Science Teacher")
        self.other_teacher = Teacher.objects.create(user=self.other_teacher_user, employee_id="T-1002")
        self.list_url = reverse("teachers:teacher-list")

    def test_admin_can_create_teacher(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, {"employee_id": "T-1003"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_teacher_can_only_see_own_profile(self):
        self.client.force_authenticate(self.teacher_user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["employee_id"], self.teacher.employee_id)
        own = self.client.get(reverse("teachers:teacher-detail", args=[self.teacher.id]))
        other = self.client.get(reverse("teachers:teacher-detail", args=[self.other_teacher.id]))
        self.assertEqual(own.status_code, status.HTTP_200_OK)
        self.assertEqual(other.status_code, status.HTTP_404_NOT_FOUND)

    def test_teacher_cannot_create_or_modify_teacher_records(self):
        self.client.force_authenticate(self.teacher_user)
        create = self.client.post(self.list_url, {"employee_id": "T-1004"}, format="json")
        update = self.client.patch(reverse("teachers:teacher-detail", args=[self.teacher.id]), {"designation": "Principal"}, format="json")
        self.assertEqual(create.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(update.status_code, status.HTTP_403_FORBIDDEN)

    def test_linked_user_must_have_teacher_role(self):
        student = User.objects.create_user(email="student@example.com", password="Test-password-123", role=User.Role.STUDENT)
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, {"employee_id": "T-1005", "user": student.id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_can_create_teacher_with_standalone_name(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, {
            "teacher_name": "New Teacher",
            "employee_id": "T-1006",
            "designation": "Assistant Teacher",
            "employment_status": "active",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["full_name"], "New Teacher")

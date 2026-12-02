from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.accounts.models import User
from .models import Student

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

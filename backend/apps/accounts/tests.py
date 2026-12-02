from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from .models import User


class UserManagerTests(APITestCase):
    def test_create_user_normalizes_email_and_defaults_to_student(self):
        user = User.objects.create_user(
            email="RIFAT@Example.COM",
            password="Strong-test-password-123",
        )

        self.assertEqual(user.email, "RIFAT@example.com")
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertFalse(user.is_staff)
        self.assertTrue(user.check_password("Strong-test-password-123"))

    def test_create_superuser_sets_privileged_flags_and_role(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="Strong-test-password-123",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, User.Role.SUPER_ADMIN)


class AuthenticationApiTests(APITestCase):
    def setUp(self):
        self.password = "Strong-test-password-123"
        self.user = User.objects.create_user(
            email="teacher@example.com",
            password=self.password,
            first_name="Test",
            last_name="Teacher",
            role=User.Role.TEACHER,
        )

    def test_email_login_returns_jwt_tokens_with_role_claim(self):
        response = self.client.post(
            reverse("accounts:token-obtain-pair"),
            {"email": self.user.email, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        access_token = AccessToken(response.data["access"])
        self.assertEqual(access_token["role"], User.Role.TEACHER)

    def test_current_user_requires_authentication(self):
        response = self.client.get(reverse("accounts:current-user"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_current_user_returns_authenticated_profile(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse("accounts:current-user"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.user.email)
        self.assertEqual(response.data["role"], User.Role.TEACHER)

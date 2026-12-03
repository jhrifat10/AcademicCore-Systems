import os
from unittest.mock import patch

from django.core.cache import cache
from django.core import mail
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from urllib.parse import urlparse, parse_qs
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from .models import User
from .permissions import (
    IsAccountant,
    IsAdminOrSuperAdmin,
    IsSchoolStaff,
    IsStudent,
    IsSuperAdmin,
    IsTeacher,
)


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


class BootstrapSuperuserTests(APITestCase):
    @patch.dict(os.environ, {
        "BOOTSTRAP_SUPERADMIN_ENABLED": "true",
        "BOOTSTRAP_SUPERADMIN_EMAIL": "bootstrap@example.com",
        "BOOTSTRAP_SUPERADMIN_PASSWORD": "Initial-strong-secret-2026!",
        "BOOTSTRAP_SUPERADMIN_FIRST_NAME": "Bootstrap",
        "BOOTSTRAP_SUPERADMIN_LAST_NAME": "Admin",
    })
    def test_bootstrap_creates_superuser_and_does_not_reset_existing_password(self):
        call_command("bootstrap_superadmin")
        user = User.objects.get(email="bootstrap@example.com")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.check_password("Initial-strong-secret-2026!"))

        with patch.dict(os.environ, {"BOOTSTRAP_SUPERADMIN_PASSWORD": "Different-strong-secret-2026!"}):
            call_command("bootstrap_superadmin")

        user.refresh_from_db()
        self.assertTrue(user.check_password("Initial-strong-secret-2026!"))
        self.assertFalse(user.check_password("Different-strong-secret-2026!"))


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

    def test_profile_can_be_retrieved_and_updated_without_changing_email_or_role(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            reverse("accounts:profile"),
            {"first_name": "Updated", "phone": "+8801700000000", "bio": "School teacher"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.phone, "+8801700000000")
        self.assertEqual(self.user.bio, "School teacher")
        self.assertEqual(self.user.email, "teacher@example.com")
        self.assertEqual(self.user.role, User.Role.TEACHER)

    def test_notification_preferences_are_persisted(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            reverse("accounts:profile"),
            {"email_fee_notifications": False, "sms_notifications": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.email_fee_notifications)
        self.assertTrue(self.user.sms_notifications)

    def test_password_change_requires_current_password_and_updates_password(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            reverse("accounts:password-change"),
            {
                "current_password": self.password,
                "new_password": "New-unique-password-2026!",
                "confirm_password": "New-unique-password-2026!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-unique-password-2026!"))
        self.assertFalse(self.user.check_password(self.password))

    def test_password_change_rejects_wrong_current_password(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            reverse("accounts:password-change"),
            {
                "current_password": "wrong-password",
                "new_password": "New-unique-password-2026!",
                "confirm_password": "New-unique-password-2026!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))


class RolePermissionTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()

    def has_access(self, permission_class, role, is_superuser=False):
        request = self.factory.get("/")
        request.user = type(
            "PermissionTestUser",
            (),
            {
                "is_authenticated": True,
                "is_superuser": is_superuser,
                "role": role,
            },
        )()
        return permission_class().has_permission(request, view=None)

    def test_each_role_has_access_to_its_own_permission(self):
        cases = (
            (IsSuperAdmin, User.Role.SUPER_ADMIN),
            (IsAdminOrSuperAdmin, User.Role.ADMIN),
            (IsTeacher, User.Role.TEACHER),
            (IsStudent, User.Role.STUDENT),
            (IsAccountant, User.Role.ACCOUNTANT),
        )

        for permission_class, role in cases:
            with self.subTest(permission=permission_class.__name__):
                self.assertTrue(self.has_access(permission_class, role))

    def test_student_cannot_access_admin_or_staff_permissions(self):
        self.assertFalse(self.has_access(IsSuperAdmin, User.Role.STUDENT))
        self.assertFalse(self.has_access(IsAdminOrSuperAdmin, User.Role.STUDENT))
        self.assertFalse(self.has_access(IsSchoolStaff, User.Role.STUDENT))

    def test_school_staff_permission_allows_admin_teacher_and_accountant(self):
        for role in (User.Role.ADMIN, User.Role.TEACHER, User.Role.ACCOUNTANT):
            with self.subTest(role=role):
                self.assertTrue(self.has_access(IsSchoolStaff, role))

    def test_django_superuser_bypasses_role_restrictions(self):
        self.assertTrue(
            self.has_access(IsSuperAdmin, User.Role.STUDENT, is_superuser=True)
        )

    def test_unknown_or_missing_role_is_denied(self):
        self.assertFalse(self.has_access(IsTeacher, "unknown"))
        self.assertFalse(self.has_access(IsTeacher, None))


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class LoginThrottleTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            email="throttle@example.com", password="Correct-password-123", role=User.Role.STUDENT,
        )

    def test_login_endpoint_blocks_after_five_failed_attempts_per_minute(self):
        url = reverse("accounts:token-obtain-pair")
        for attempt in range(5):
            response = self.client.post(
                url, {"email": self.user.email, "password": "wrong-password"}, format="json",
            )
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED, attempt)
        blocked = self.client.post(
            url, {"email": self.user.email, "password": "wrong-password"}, format="json",
        )
        self.assertEqual(blocked.status_code, status.HTTP_429_TOO_MANY_REQUESTS)


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    FRONTEND_BASE_URL="https://school.example",
)
class PasswordResetApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        mail.outbox = []
        self.password = "Original-password-123!"
        self.user = User.objects.create_user(
            email="recover@example.com", password=self.password, role=User.Role.STUDENT,
        )

    def test_password_reset_request_sends_link_without_revealing_account_state(self):
        response = self.client.post(
            "/api/auth/password/reset/request/",
            {"email": self.user.email},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("reset-password.html?uid=", mail.outbox[0].body)

    def test_password_reset_link_changes_password_and_cannot_be_reused(self):
        self.client.post(
            "/api/auth/password/reset/request/",
            {"email": self.user.email},
            format="json",
        )
        reset_link = mail.outbox[0].body.split("secure link to reset your password:\n", 1)[1].splitlines()[0]
        query = parse_qs(urlparse(reset_link).query)
        payload = {
            "uid": query["uid"][0],
            "token": query["token"][0],
            "new_password": "A-new-unique-password-2026!",
            "confirm_password": "A-new-unique-password-2026!",
        }
        response = self.client.post("/api/auth/password/reset/confirm/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(payload["new_password"]))
        reused = self.client.post("/api/auth/password/reset/confirm/", payload, format="json")
        self.assertEqual(reused.status_code, status.HTTP_400_BAD_REQUEST)

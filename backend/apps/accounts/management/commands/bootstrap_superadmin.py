import os

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Create or repair the initial production superuser."

    def handle(self, *args, **options):
        if os.getenv("BOOTSTRAP_SUPERADMIN_ENABLED", "").lower() != "true":
            self.stdout.write("Superuser bootstrap disabled.")
            return

        email = os.getenv("BOOTSTRAP_SUPERADMIN_EMAIL", "").strip().lower()
        password = os.getenv("BOOTSTRAP_SUPERADMIN_PASSWORD", "")
        first_name = os.getenv("BOOTSTRAP_SUPERADMIN_FIRST_NAME", "").strip()
        last_name = os.getenv("BOOTSTRAP_SUPERADMIN_LAST_NAME", "").strip()

        if not all([email, password, first_name, last_name]):
            raise CommandError("Required superuser environment variables are missing.")

        User = get_user_model()

        with transaction.atomic():
            user = User.objects.filter(email__iexact=email).first()

            if user is None:
                user = User(email=email)

            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            user.role = User.Role.SUPER_ADMIN
            user.is_active = True
            user.is_staff = True
            user.is_superuser = True

            validate_password(password, user=user)
            user.set_password(password)
            user.save()

        # Use the same username argument that Django's admin login form supplies.
        authenticated = authenticate(username=email, password=password)

        self.stdout.write(self.style.SUCCESS("Production superuser is ready."))
        self.stdout.write(f"SUPERADMIN_EMAIL: {email}")
        self.stdout.write(f"SUPERADMIN_ACTIVE: {user.is_active}")
        self.stdout.write(f"SUPERADMIN_STAFF: {user.is_staff}")
        self.stdout.write(f"SUPERADMIN_ROLE: {user.role}")
        self.stdout.write(f"PASSWORD_MATCHES_ENV: {user.check_password(password)}")
        self.stdout.write(f"DJANGO_ADMIN_STYLE_AUTHENTICATION_OK: {authenticated is not None}")

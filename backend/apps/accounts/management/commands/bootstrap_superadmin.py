import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Create the initial production superuser."

    def handle(self, *args, **options):
        if os.getenv("BOOTSTRAP_SUPERADMIN_ENABLED", "").lower() != "true":
            self.stdout.write("Superuser bootstrap disabled.")
            return

        email = os.getenv("BOOTSTRAP_SUPERADMIN_EMAIL", "").strip()
        password = os.getenv("BOOTSTRAP_SUPERADMIN_PASSWORD", "")
        first_name = os.getenv("BOOTSTRAP_SUPERADMIN_FIRST_NAME", "").strip()
        last_name = os.getenv("BOOTSTRAP_SUPERADMIN_LAST_NAME", "").strip()

        if not all([email, password, first_name, last_name]):
            raise CommandError("Required environment variables are missing.")

        User = get_user_model()

        with transaction.atomic():
            existing = User.objects.filter(email=email).first()

            if existing:
                if existing.is_superuser and existing.is_staff:
                    self.stdout.write("Superuser already exists.")
                    return
                raise CommandError("Email already belongs to a non-superuser.")

            user = User(email=email, first_name=first_name, last_name=last_name)
            validate_password(password, user=user)

            User.objects.create_superuser(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )

        self.stdout.write(self.style.SUCCESS("Production superuser created."))

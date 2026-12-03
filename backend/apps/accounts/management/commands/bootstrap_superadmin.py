import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Create the initial production superuser without resetting existing credentials."

    def handle(self, *args, **options):
        if os.getenv("BOOTSTRAP_SUPERADMIN_ENABLED", "").lower() != "true":
            self.stdout.write("Superuser bootstrap disabled.")
            return

        email = os.getenv("BOOTSTRAP_SUPERADMIN_EMAIL", "").strip().lower()
        password = os.getenv("BOOTSTRAP_SUPERADMIN_PASSWORD", "")
        first_name = os.getenv("BOOTSTRAP_SUPERADMIN_FIRST_NAME", "").strip()
        last_name = os.getenv("BOOTSTRAP_SUPERADMIN_LAST_NAME", "").strip()

        if not all((email, password, first_name, last_name)):
            raise CommandError("Required superuser environment variables are missing.")

        User = get_user_model()

        with transaction.atomic():
            user = User.objects.filter(email__iexact=email).first()
            created = user is None

            if created:
                user = User(email=email)
                validate_password(password, user=user)
                user.set_password(password)

            # Repair account privileges and display name, but never overwrite an
            # existing administrator's password during an ordinary deployment.
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            user.role = User.Role.SUPER_ADMIN
            user.is_active = True
            user.is_staff = True
            user.is_superuser = True
            user.save()

        self.stdout.write(self.style.SUCCESS(
            "Production superuser created." if created else "Production superuser verified; existing password preserved."
        ))
        self.stdout.write(f"SUPERADMIN_EMAIL: {email}")
        self.stdout.write(f"SUPERADMIN_CREATED: {created}")
        self.stdout.write(f"SUPERADMIN_ACTIVE: {user.is_active}")
        self.stdout.write(f"SUPERADMIN_STAFF: {user.is_staff}")
        self.stdout.write(f"SUPERADMIN_ROLE: {user.role}")

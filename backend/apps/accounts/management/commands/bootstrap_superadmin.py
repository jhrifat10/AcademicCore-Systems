
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Create or update the initial production superuser."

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
            user = User.objects.filter(email=email).first()

            if user:
                if not user.is_superuser or not user.is_staff:
                    raise CommandError("Email belongs to a non-superuser.")

                validate_password(password, user=user)
                user.set_password(password)
                user.first_name = first_name
                user.last_name = last_name
                user.save(update_fields=[
                    "password", "first_name", "last_name"
                ])
                self.stdout.write(self.style.SUCCESS(
                    "Production superuser password updated."
                ))
            else:
                new_user = User(
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                )
                validate_password(password, user=new_user)

                User.objects.create_superuser(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                )
                self.stdout.write(self.style.SUCCESS(
                    "Production superuser created."
                ))

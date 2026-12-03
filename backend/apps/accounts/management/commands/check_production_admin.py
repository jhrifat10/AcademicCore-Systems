from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def handle(self, *args, **options):
        User = get_user_model()
        email = "jhrifat10@gmail.com"
        user = User.objects.filter(email=email).first()

        if not user:
            self.stdout.write("RESULT: USER NOT FOUND")
            return

        self.stdout.write(f"EMAIL: {user.email}")
        self.stdout.write(f"IS_ACTIVE: {user.is_active}")
        self.stdout.write(f"IS_STAFF: {user.is_staff}")
        self.stdout.write(f"IS_SUPERUSER: {user.is_superuser}")
        self.stdout.write(f"ROLE: {user.role}")
        self.stdout.write(f"PASSWORD_SET: {user.has_usable_password()}")

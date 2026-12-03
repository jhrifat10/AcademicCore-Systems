import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("admission_number", models.CharField(max_length=30, unique=True)),
                ("date_of_birth", models.DateField(blank=True, null=True)),
                ("gender", models.CharField(blank=True, choices=[("male", "Male"), ("female", "Female"), ("other", "Other")], max_length=10)),
                ("guardian_name", models.CharField(blank=True, max_length=150)),
                ("guardian_phone", models.CharField(blank=True, max_length=30)),
                ("address", models.TextField(blank=True)),
                ("admission_date", models.DateField(default=django.utils.timezone.localdate)),
                ("status", models.CharField(choices=[("active", "Active"), ("inactive", "Inactive"), ("graduated", "Graduated"), ("transferred", "Transferred")], default="active", max_length=15)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="student_record", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("admission_number",)},
        ),
        migrations.AddIndex(model_name="student", index=models.Index(fields=["status"], name="student_status_idx")),
    ]

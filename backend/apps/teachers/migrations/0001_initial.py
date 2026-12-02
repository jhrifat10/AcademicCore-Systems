import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Teacher",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("employee_id", models.CharField(max_length=30, unique=True)),
                ("designation", models.CharField(blank=True, max_length=100)),
                ("qualification", models.CharField(blank=True, max_length=200)),
                ("phone", models.CharField(blank=True, max_length=30)),
                ("hire_date", models.DateField(blank=True, null=True)),
                ("employment_status", models.CharField(choices=[("active", "Active"), ("inactive", "Inactive"), ("on_leave", "On Leave")], default="active", max_length=15)),
                ("address", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="teacher_record", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("employee_id",)},
        ),
        migrations.AddIndex(model_name="teacher", index=models.Index(fields=["employment_status"], name="teacher_status_idx")),
    ]

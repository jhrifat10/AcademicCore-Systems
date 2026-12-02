import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("academics", "0001_initial"),
        ("students", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="StudentEnrollment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("roll_number", models.PositiveSmallIntegerField()),
                ("enrollment_date", models.DateField(default=django.utils.timezone.localdate)),
                ("status", models.CharField(choices=[("active", "Active"), ("completed", "Completed"), ("transferred", "Transferred")], default="active", max_length=15)),
                ("academic_year", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="student_enrollments", to="academics.academicyear")),
                ("section", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="student_enrollments", to="academics.section")),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="enrollments", to="students.student")),
            ],
            options={"ordering": ("section__school_class__display_order", "section__name", "roll_number")},
        ),
        migrations.AddConstraint(model_name="studentenrollment", constraint=models.UniqueConstraint(fields=("student", "academic_year"), name="unique_student_academic_year_enrollment")),
        migrations.AddConstraint(model_name="studentenrollment", constraint=models.UniqueConstraint(fields=("section", "roll_number"), name="unique_section_roll_number")),
        migrations.AddConstraint(model_name="studentenrollment", constraint=models.CheckConstraint(condition=models.Q(("roll_number__gt", 0)), name="enrollment_roll_positive")),
        migrations.AddIndex(model_name="studentenrollment", index=models.Index(fields=["academic_year", "section", "status"], name="enrollment_year_section_idx")),
    ]

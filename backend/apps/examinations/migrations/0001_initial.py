import django.db.models.deletion
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("academics", "0001_initial"),
        ("students", "0002_studentenrollment"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="Exam",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("exam_type", models.CharField(choices=[("class_test", "Class Test"), ("monthly", "Monthly Examination"), ("midterm", "Midterm"), ("final", "Final Examination"), ("model_test", "Model Test"), ("other", "Other")], default="other", max_length=20)),
                ("start_date", models.DateField()),
                ("end_date", models.DateField()),
                ("status", models.CharField(choices=[("draft", "Draft"), ("scheduled", "Scheduled"), ("in_progress", "In Progress"), ("completed", "Completed"), ("cancelled", "Cancelled")], default="draft", max_length=20)),
                ("description", models.CharField(blank=True, max_length=500)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("academic_year", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="exams", to="academics.academicyear")),
                ("school_class", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="exams", to="academics.schoolclass")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_exams", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("-start_date", "name")},
        ),
        migrations.CreateModel(
            name="ExamSubject",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("exam_date", models.DateField()),
                ("start_time", models.TimeField(blank=True, null=True)),
                ("end_time", models.TimeField(blank=True, null=True)),
                ("room", models.CharField(blank=True, max_length=50)),
                ("max_marks", models.DecimalField(decimal_places=2, default=Decimal("100.00"), max_digits=7)),
                ("pass_marks", models.DecimalField(decimal_places=2, default=Decimal("33.00"), max_digits=7)),
                ("exam", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="exam_subjects", to="examinations.exam")),
                ("subject", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="exam_subjects", to="academics.subject")),
            ],
            options={"ordering": ("exam_date", "start_time", "subject__name")},
        ),
        migrations.CreateModel(
            name="ExamResult",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("marks_obtained", models.DecimalField(decimal_places=2, max_digits=7)),
                ("remarks", models.CharField(blank=True, max_length=300)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("entered_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="entered_exam_results", to=settings.AUTH_USER_MODEL)),
                ("exam_subject", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="results", to="examinations.examsubject")),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="exam_results", to="students.student")),
            ],
            options={"ordering": ("student__admission_number",)},
        ),
        migrations.AddConstraint(model_name="exam", constraint=models.UniqueConstraint(fields=("name", "academic_year", "school_class"), name="unique_exam_class_year")),
        migrations.AddConstraint(model_name="exam", constraint=models.CheckConstraint(condition=models.Q(("end_date__gte", models.F("start_date"))), name="exam_valid_dates")),
        migrations.AddIndex(model_name="exam", index=models.Index(fields=["academic_year", "school_class", "status"], name="exam_class_status_idx")),
        migrations.AddConstraint(model_name="examsubject", constraint=models.UniqueConstraint(fields=("exam", "subject"), name="unique_exam_subject")),
        migrations.AddConstraint(model_name="examsubject", constraint=models.CheckConstraint(condition=models.Q(("max_marks__gt", 0)), name="exam_subject_max_positive")),
        migrations.AddConstraint(model_name="examsubject", constraint=models.CheckConstraint(condition=models.Q(("pass_marks__gte", 0)), name="exam_subject_pass_nonnegative")),
        migrations.AddConstraint(model_name="examsubject", constraint=models.CheckConstraint(condition=models.Q(("pass_marks__lte", models.F("max_marks"))), name="exam_subject_pass_lte_max")),
        migrations.AddConstraint(model_name="examresult", constraint=models.UniqueConstraint(fields=("exam_subject", "student"), name="unique_exam_result_student")),
        migrations.AddConstraint(model_name="examresult", constraint=models.CheckConstraint(condition=models.Q(("marks_obtained__gte", 0)), name="exam_result_marks_nonnegative")),
        migrations.AddIndex(model_name="examresult", index=models.Index(fields=["student", "exam_subject"], name="exam_result_student_subject_idx")),
    ]

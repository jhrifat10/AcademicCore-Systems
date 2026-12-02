import django.db.models.deletion
from django.db import migrations, models
class Migration(migrations.Migration):
    initial = True
    dependencies = [("teachers", "0001_initial")]
    operations = [
        migrations.CreateModel(name="AcademicYear", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=30, unique=True)), ("start_date", models.DateField()),
            ("end_date", models.DateField()), ("is_current", models.BooleanField(default=False)),
        ], options={"ordering": ("-start_date",)}),
        migrations.CreateModel(name="SchoolClass", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=60, unique=True)), ("code", models.SlugField(max_length=20, unique=True)),
            ("display_order", models.PositiveSmallIntegerField(default=0)), ("is_active", models.BooleanField(default=True)),
        ], options={"ordering": ("display_order", "name"), "verbose_name": "Class", "verbose_name_plural": "Classes"}),
        migrations.CreateModel(name="Section", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=30)), ("capacity", models.PositiveSmallIntegerField(default=40)),
            ("is_active", models.BooleanField(default=True)),
            ("academic_year", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="sections", to="academics.academicyear")),
            ("class_teacher", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="class_sections", to="teachers.teacher")),
            ("school_class", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="sections", to="academics.schoolclass")),
        ]),
        migrations.CreateModel(name="Subject", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=100, unique=True)), ("code", models.CharField(max_length=20, unique=True)),
            ("is_active", models.BooleanField(default=True)),
            ("classes", models.ManyToManyField(blank=True, related_name="subjects", to="academics.schoolclass")),
            ("teachers", models.ManyToManyField(blank=True, related_name="subjects", to="teachers.teacher")),
        ], options={"ordering": ("name",)}),
        migrations.AddConstraint(model_name="academicyear", constraint=models.CheckConstraint(condition=models.Q(("end_date__gt", models.F("start_date"))), name="academic_year_valid_dates")),
        migrations.AddConstraint(model_name="academicyear", constraint=models.UniqueConstraint(condition=models.Q(("is_current", True)), fields=("is_current",), name="one_current_academic_year")),
        migrations.AddConstraint(model_name="section", constraint=models.UniqueConstraint(fields=("school_class", "academic_year", "name"), name="unique_section_class_year")),
        migrations.AddConstraint(model_name="section", constraint=models.CheckConstraint(condition=models.Q(("capacity__gt", 0)), name="section_capacity_positive")),
    ]

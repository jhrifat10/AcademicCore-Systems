from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("students", "0002_studentenrollment")]
    operations = [
        migrations.AddField(
            model_name="student",
            name="student_name",
            field=models.CharField(blank=True, max_length=150),
        ),
    ]

from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("teachers", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="teacher",
            name="teacher_name",
            field=models.CharField(blank=True, max_length=150),
        ),
    ]

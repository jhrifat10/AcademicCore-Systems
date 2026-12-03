from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("examinations", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="exam",
            name="results_published",
            field=models.BooleanField(
                default=False,
                help_text="When enabled, students can view results for this exam.",
            ),
        ),
    ]

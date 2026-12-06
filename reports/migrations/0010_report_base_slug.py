from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("reports", "0009_report_competitive_environment_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="report",
            name="base_slug",
            field=models.SlugField(blank=True, db_index=True, max_length=500),
        ),
    ]
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("annotations", "0003_alter_image_is_active"),
    ]

    operations = [
        migrations.CreateModel(
            name="Annotation",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "shape_type",
                    models.CharField(
                        choices=[
                            ("rectangle", "Rectangle"),
                            ("circle", "Circle"),
                            ("line", "Line"),
                        ],
                        max_length=20,
                    ),
                ),
                ("start_x", models.FloatField()),
                ("start_y", models.FloatField()),
                ("end_x", models.FloatField()),
                ("end_y", models.FloatField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "image",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="annotations",
                        to="annotations.image",
                    ),
                ),
            ],
        ),
    ]
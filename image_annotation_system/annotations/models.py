from django.db import models


class Image(models.Model):
    image = models.ImageField(upload_to="images/")
    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )
    is_active = models.BooleanField(
        default=False
    )
    source_key = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True
    )
    def __str__(self):
        return f"Image {self.id}"

class Annotation(models.Model):

    class ShapeType(models.TextChoices):
        RECTANGLE = "rectangle", "Rectangle"
        CIRCLE = "circle", "Circle"
        LINE = "line", "Line"

    image = models.ForeignKey(
        Image,
        on_delete=models.CASCADE,
        related_name="annotations"
    )

    shape_type = models.CharField(
        max_length=20,
        choices=ShapeType.choices
    )

    start_x = models.FloatField()
    start_y = models.FloatField()
    end_x = models.FloatField()
    end_y = models.FloatField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.shape_type} - Image {self.image_id}"


class CariesRegion(models.Model):

    image = models.ForeignKey(
        Image,
        on_delete=models.CASCADE,
        related_name="caries_regions"
    )

    class_id = models.IntegerField()

    center_x = models.FloatField()
    center_y = models.FloatField()

    width = models.FloatField()
    height = models.FloatField()

    source_line = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["image", "source_line"],
                name="unique_caries_region_source_line"
            ),
            models.CheckConstraint(
                condition=models.Q(class_id__gte=0),
                name="caries_class_id_non_negative"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(center_x__gte=0)
                    & models.Q(center_x__lte=1)
                    & models.Q(center_y__gte=0)
                    & models.Q(center_y__lte=1)
                    & models.Q(width__gt=0)
                    & models.Q(width__lte=1)
                    & models.Q(height__gt=0)
                    & models.Q(height__lte=1)
                ),
                name="valid_caries_region_coordinates"
            ),
        ]

    def __str__(self):
        return (
            f"Region {self.id} - "
            f"Image {self.image_id} - "
            f"Class {self.class_id}"
        )

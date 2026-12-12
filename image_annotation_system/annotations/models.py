from django.db import models

class Image(models.Model):
    image = models.ImageField(upload_to="images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=False)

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

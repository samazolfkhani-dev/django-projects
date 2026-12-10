from django.contrib import admin
from .models import Image, Annotation


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ("id", "image", "uploaded_at")
    ordering = ("-uploaded_at",)


@admin.register(Annotation)
class AnnotationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "image",
        "shape_type",
        "created_at",
    )

    list_filter = ("shape_type", "created_at")


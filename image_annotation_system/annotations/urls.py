from django.urls import path

from .views import (
    index_page,
    ActiveImageAPIView,
    ImageUploadAPIView,
)

urlpatterns = [
    path("", index_page, name="index"),

    path(
        "api/images/active/",
        ActiveImageAPIView.as_view(),
        name="active-image",
    ),

    path(
        "api/images/",
        ImageUploadAPIView.as_view(),
        name="image-upload",
    ),
]
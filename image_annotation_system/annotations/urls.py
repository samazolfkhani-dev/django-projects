
from django.urls import path

from .views import (
    index_page,
    ActiveImageAPIView,
    ImageUploadAPIView,
    ImageAnnotationAPIView,
    StudentEvaluationAPIView,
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

    path(
        "api/images/<int:image_id>/annotations/",
        ImageAnnotationAPIView.as_view(),
        name="image-annotations",
    ),

    path(
        "api/images/<int:image_id>/evaluate/",
        StudentEvaluationAPIView.as_view(),
        name="student-evaluation"
    ),
]

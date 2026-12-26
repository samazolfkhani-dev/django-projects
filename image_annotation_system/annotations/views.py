from django.shortcuts import render, get_object_or_404
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Image, Annotation, CariesRegion
from .serializers import (
    ImageSerializer,
    AnnotationSerializer,
    StudentSubmissionSerializer,
)
from .evaluation import evaluate_image, region_to_box


def index_page(request):
    return render(request, "annotations/index.html")


class ActiveImageAPIView(APIView):

    def get(self, request):

        image = Image.objects.filter(
            is_active=True
        ).order_by("-uploaded_at").first()

        if image is None:
            return Response(
                None,
                status=status.HTTP_200_OK
            )

        serializer = ImageSerializer(
            image,
            context={"request": request}
        )

        return Response(serializer.data)


class ImageUploadAPIView(APIView):

    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        serializer = ImageSerializer(
            data=request.data,
            context={"request": request}
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            Image.objects.filter(
                is_active=True
            ).update(is_active=False)

            new_image = serializer.save(is_active=True)

        response_serializer = ImageSerializer(
            new_image,
            context={"request": request}
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )


class ImageAnnotationAPIView(APIView):

    def post(self, request, image_id):

        image = get_object_or_404(
            Image,
            id=image_id
        )

        serializer = AnnotationSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        annotation = serializer.save(
            image=image
        )

        return Response(
            AnnotationSerializer(annotation).data,
            status=status.HTTP_201_CREATED
        )
    
    def get(self, request, image_id):

        image = get_object_or_404(
            Image,
            id=image_id
        )

        annotations = Annotation.objects.filter(
            image=image
        ).order_by("created_at", "id")

        serializer = AnnotationSerializer(
            annotations,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

class StudentEvaluationAPIView(APIView):

    def post(self, request, image_id):

        image = get_object_or_404(
            Image,
            id=image_id
        )

        serializer = StudentSubmissionSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        student_boxes = serializer.validated_data["boxes"]

        try:

            result = evaluate_image(
                image=image,
                student_boxes=student_boxes,
                iou_threshold=0.5
            )

        except ValueError as error:

            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        correct_regions = []

        regions = image.caries_regions.all().order_by("id")

        for region in regions:

            correct_regions.append({
                "region_id": region.id,
                "class_id": region.class_id,
                **region_to_box(region)
            })

        response_data = {
            "image_id": image.id,
            "score": result["score"],
            "true_positives": result["true_positives"],
            "false_positives": result["false_positives"],
            "false_negatives": result["false_negatives"],
            "matches": result["matches"],
            "correct_regions": correct_regions,
        }

        return Response(
            response_data,
            status=status.HTTP_200_OK
        )
from django.shortcuts import render, get_object_or_404
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Image, Annotation
from .serializers import ImageSerializer, AnnotationSerializer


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
    

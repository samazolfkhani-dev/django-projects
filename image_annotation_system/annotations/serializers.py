from rest_framework import serializers
from .models import Image, Annotation

class ImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    class Meta:
        model = Image
        fields = [
            "id",
            "image",
            "image_url",
            "uploaded_at",
            "is_active",
        ]
        read_only_fields = [
            "id",
            "image_url",
            "uploaded_at",
            "is_active",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(obj.image.url)

        return obj.image.url

    def validate_image(self, value):

        max_size = 10 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "Image size must not exceed 10 MB."
            )

        return value



class AnnotationSerializer(serializers.ModelSerializer):

    start_x = serializers.FloatField(
        min_value=0,
        max_value=1
    )

    start_y = serializers.FloatField(
        min_value=0,
        max_value=1
    )

    end_x = serializers.FloatField(
        min_value=0,
        max_value=1
    )

    end_y = serializers.FloatField(
        min_value=0,
        max_value=1
    )

    class Meta:
        model = Annotation

        fields = [
            "id",
            "image",
            "shape_type",
            "start_x",
            "start_y",
            "end_x",
            "end_y",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "image",
            "created_at",
        ]

MAX_STUDENT_BOXES = 20
MAX_BOX_AREA = 0.60
MAX_TOTAL_BOX_AREA = 0.65

class StudentBoxSerializer(serializers.Serializer):

    x_min = serializers.FloatField(min_value=0, max_value=1)
    y_min = serializers.FloatField(min_value=0, max_value=1)
    x_max = serializers.FloatField(min_value=0, max_value=1)
    y_max = serializers.FloatField(min_value=0, max_value=1)

    def validate(self, attrs):

        if attrs["x_min"] >= attrs["x_max"]:
            raise serializers.ValidationError(
                "Invalid horizontal coordinates."
            )

        if attrs["y_min"] >= attrs["y_max"]:
            raise serializers.ValidationError(
                "Invalid vertical coordinates."
            )

        return attrs


class StudentSubmissionSerializer(serializers.Serializer):

    boxes = StudentBoxSerializer(
        many=True,
        allow_empty=True
    )

    def validate_boxes(self, boxes):

        if len(boxes) > MAX_STUDENT_BOXES:
            raise serializers.ValidationError(
                "Too many selected regions."
            )

        total_area = 0

        for box in boxes:

            width = box["x_max"] - box["x_min"]
            height = box["y_max"] - box["y_min"]

            area = width * height

            if area > MAX_BOX_AREA:
                raise serializers.ValidationError(
                    "A selected region is too large."
                )

            total_area += area

        if total_area > MAX_TOTAL_BOX_AREA:
            raise serializers.ValidationError(
                "The total selected area is too large."
            )

        return boxes
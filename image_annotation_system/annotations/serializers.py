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

from rest_framework import serializers
from .models import Image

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
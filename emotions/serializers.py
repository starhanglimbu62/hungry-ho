from rest_framework import serializers

from .models import EmotionLog


class EmotionLogSerializer(serializers.ModelSerializer):
    confidence_percent = serializers.FloatField(read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = EmotionLog
        fields = [
            "id",
            "user",
            "username",
            "emotion",
            "confidence",
            "confidence_percent",
            "image_url",
            "timestamp",
        ]
        read_only_fields = ["id", "user", "timestamp"]

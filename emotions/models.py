from django.conf import settings
from django.db import models


class EmotionLog(models.Model):
    """Stores a detected facial emotion for a user."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    emotion = models.CharField(max_length=50)
    # Confidence as percentage (0-100).
    confidence = models.FloatField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)
    image_url = models.URLField(blank=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.user_id}:{self.emotion} ({self.confidence}%)"

    @property
    def confidence_percent(self) -> float:
        value = float(self.confidence or 0)
        return value * 100 if 0 <= value <= 1 else value

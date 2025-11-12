from django.db import models
from users.models import User

class EmotionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    emotion = models.CharField(max_length=50)
    confidence = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    image_url = models.URLField(blank=True)
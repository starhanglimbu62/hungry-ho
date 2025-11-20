from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import EmotionLog
from .serializers import EmotionLogSerializer
from .services import detect_emotion

class AnalyzeView(APIView):
    permission_classes = []

    def post(self, request):
        try:
            image_base64 = request.data.get('image_base64')
            if not image_base64:
                return Response({"error": "Image data is required"}, status=status.HTTP_400_BAD_REQUEST)

            # Detect emotion using external service
            emotion_data = detect_emotion(image_base64)
            emotion = emotion_data.get('emotion', 'neutral')
            confidence = emotion_data.get('confidence', 50)

            if request.user.is_authenticated:
                log = EmotionLog.objects.create(
                    user=request.user,
                    emotion=emotion,
                    confidence=confidence
                )
                return Response(EmotionLogSerializer(log).data, status=status.HTTP_201_CREATED)
            else:
                return Response({
                    "emotion": emotion,
                    "confidence": confidence,
                    "message": "Login to save emotion history"
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        try:
            logs = EmotionLog.objects.all()[:10]
            if logs.exists():
                return Response(EmotionLogSerializer(logs, many=True).data)
            else:
                return Response({
                    "message": "No emotion logs yet",
                    "description": "POST to create emotion logs"
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class HistoryView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            if request.user.is_authenticated:
                logs = EmotionLog.objects.filter(user=request.user).order_by('-timestamp')
                return Response({
                    "user": request.user.username,
                    "total_logs": logs.count(),
                    "data": EmotionLogSerializer(logs, many=True).data
                }, status=status.HTTP_200_OK)
            else:
                logs = EmotionLog.objects.all().order_by('-timestamp')[:5]
                return Response({
                    "total_available": EmotionLog.objects.count(),
                    "showing": logs.count(),
                    "data": EmotionLogSerializer(logs, many=True).data
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
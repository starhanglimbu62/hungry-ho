from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import EmotionLog
from .serializers import EmotionLogSerializer
from .services.detector import EmotionDetectionError, analyze_emotion


class AnalyzeView(APIView):
    """Analyze a face image and optionally persist the result."""

    permission_classes = [AllowAny]

    def post(self, request):
        image_base64 = request.data.get("image_base64") or request.data.get("image")
        if not image_base64:
            return Response({"error": "image_base64 is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            result = analyze_emotion(image_base64).as_dict()
        except EmotionDetectionError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if request.user.is_authenticated:
            log = EmotionLog.objects.create(
                user=request.user,
                emotion=result["emotion"],
                confidence=round(result["confidence"] * 100, 2),
            )
            data = EmotionLogSerializer(log).data
            data.update({"face_detected": result["face_detected"], "source": result["source"]})
            return Response(data, status=status.HTTP_201_CREATED)

        return Response(
            {
                "emotion": result["emotion"],
                "confidence": round(result["confidence"] * 100, 2),
                "face_detected": result["face_detected"],
                "source": result["source"],
                "saved": False,
            },
            status=status.HTTP_200_OK,
        )

    def get(self, request):
        if request.user.is_authenticated:
            qs = EmotionLog.objects.filter(user=request.user)[:10]
        else:
            qs = EmotionLog.objects.none()
        return Response(EmotionLogSerializer(qs, many=True).data)


class HistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logs = EmotionLog.objects.filter(user=request.user).order_by("-timestamp")
        return Response(
            {
                "user": request.user.username,
                "total_logs": logs.count(),
                "data": EmotionLogSerializer(logs[:100], many=True).data,
            },
            status=status.HTTP_200_OK,
        )

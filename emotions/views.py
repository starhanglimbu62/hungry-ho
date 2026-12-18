from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .api import (
    EmotionAnalyzeAnonThrottle,
    EmotionAnalyzeUserThrottle,
    analyze_emotion_request,
)
from .models import EmotionLog
from .serializers import EmotionLogSerializer


class AnalyzeView(APIView):
    """Analyze a face image and optionally persist the result."""

    permission_classes = [AllowAny]
    throttle_classes = [EmotionAnalyzeAnonThrottle, EmotionAnalyzeUserThrottle]

    def post(self, request):
        return analyze_emotion_request(request)


class HistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logs = EmotionLog.objects.filter(user=request.user).order_by("-timestamp")[:100]
        return Response(
            {
                "user": request.user.username,
                "total_logs": EmotionLog.objects.filter(user=request.user).count(),
                "data": EmotionLogSerializer(logs, many=True).data,
            },
            status=status.HTTP_200_OK,
        )

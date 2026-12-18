"""Emotion analysis API endpoints.

POST /api/emotions/analyze/
Body: {"image_base64": "<base64 or data URL>"}

Returns the detected facial emotion. If the request is authenticated, the
result is stored as an EmotionLog.
"""

from __future__ import annotations

import logging

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

from .models import EmotionLog
from .serializers import EmotionLogSerializer
from .services.detector import EmotionDetectionError, analyze_emotion as detect_emotion

logger = logging.getLogger(__name__)


class EmotionAnalyzeAnonThrottle(AnonRateThrottle):
    scope = "emotion_analyze"


class EmotionAnalyzeUserThrottle(UserRateThrottle):
    scope = "emotion_analyze"


def _confidence_percent(value: float) -> int:
    # Detector returns 0..1 confidence ratio.
    try:
        return max(0, min(100, int(round(float(value) * 100))))
    except (TypeError, ValueError):
        return 0


def analyze_emotion_request(request):
    """Core emotion-analysis handler used by both function and class views."""
    image_base64 = request.data.get("image_base64") or request.data.get("image")
    if not isinstance(image_base64, str) or not image_base64.strip():
        return Response(
            {"error": "image_base64 is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        result = detect_emotion(image_base64).as_dict()
    except EmotionDetectionError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        logger.exception("Emotion analysis failed")
        return Response(
            {"error": "Could not analyze emotion. Please try a clearer face photo."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    confidence_pct = _confidence_percent(result.get("confidence", 0))

    if getattr(request, "user", None) and request.user.is_authenticated:
        log = EmotionLog.objects.create(
            user=request.user,
            emotion=result.get("emotion", "Neutral"),
            confidence=confidence_pct,
        )
        data = EmotionLogSerializer(log).data
        data.update(
            {
                "face_detected": bool(result.get("face_detected")),
                "source": result.get("source", "unknown"),
                "confidence_ratio": result.get("confidence", 0.0),
                "confidence": confidence_pct,
                "saved": True,
            }
        )
        return Response(data, status=status.HTTP_201_CREATED)

    return Response(
        {
            "emotion": result.get("emotion", "Neutral"),
            "confidence": confidence_pct,
            "confidence_ratio": result.get("confidence", 0.0),
            "face_detected": bool(result.get("face_detected")),
            "source": result.get("source", "unknown"),
            "saved": False,
            "message": "Login to save emotion history.",
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([EmotionAnalyzeAnonThrottle, EmotionAnalyzeUserThrottle])
def analyze_emotion_view(request):
    return analyze_emotion_request(request)


# Backwards-compatible name (urls.py imports analyze_emotion)
analyze_emotion = analyze_emotion_view

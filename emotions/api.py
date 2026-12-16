"""Emotion analysis API endpoints.

POST /api/emotions/analyze/
Body: {"image_base64": "<base64 or data URL>"}

Returns the detected facial emotion. If the request is authenticated, the
result is stored as an EmotionLog.
"""

from __future__ import annotations

import logging

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import EmotionLog
from .serializers import EmotionLogSerializer
from .services.detector import EmotionDetectionError, analyze_emotion as detect_emotion

logger = logging.getLogger(__name__)


@api_view(["POST"])
@permission_classes([AllowAny])
def analyze_emotion_view(request):
    image_base64 = request.data.get("image_base64") or request.data.get("image")
    if not image_base64:
        return Response(
            {"error": "image_base64 is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        result = detect_emotion(image_base64)
    except EmotionDetectionError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        logger.exception("Emotion analysis failed")
        return Response(
            {"error": "Could not analyze emotion. Please try a clearer face photo."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    payload = result.as_dict()

    if request.user.is_authenticated:
        log = EmotionLog.objects.create(
            user=request.user,
            emotion=payload["emotion"],
            # store as percentage for compatibility with existing integer-like values
            confidence=round(payload["confidence"] * 100, 2),
        )
        data = EmotionLogSerializer(log).data
        data.update(
            {
                "face_detected": payload["face_detected"],
                "source": payload["source"],
                "confidence_ratio": payload["confidence"],
            }
        )
        return Response(data, status=status.HTTP_201_CREATED)

    return Response(
        {
            "emotion": payload["emotion"],
            "confidence": round(payload["confidence"] * 100, 2),
            "confidence_ratio": payload["confidence"],
            "face_detected": payload["face_detected"],
            "source": payload["source"],
            "saved": False,
            "message": "Login to save emotion history.",
        },
        status=status.HTTP_200_OK,
    )


# Backwards-compatible name (urls.py imports analyze_emotion)
analyze_emotion = analyze_emotion_view

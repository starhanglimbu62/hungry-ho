import base64
import cv2
import numpy as np
from openai import OpenAI
from django.conf import settings
from rest_framework.exceptions import APIException

class OpenCVEmotionService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def process_base64_image(self, image_base64):
        try:
            image_bytes = base64.b64decode(image_base64)
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError("Invalid image data")
            img_resized = cv2.resize(img, (512, 512))
            _, buffer = cv2.imencode('.jpg', img_resized)
            processed_base64 = base64.b64encode(buffer).decode('utf-8')
            response = self.client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {"role": "user", "content": [
                        {"type": "text", "text": "Analyze the facial expression and detect the primary emotion (happy, sad, angry, neutral). Provide emotion keyword and confidence (0-100)."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{processed_base64}"}}
                    ]}
                ],
                max_tokens=50
            )
            emotion_text = response.choices[0].message.content.strip()
            emotion, confidence = emotion_text.split(' - ')
            return {"emotion": emotion.lower(), "confidence": int(confidence)}
        except Exception as e:
            raise APIException(str(e))

def detect_emotion(image_base64):
    """Detect emotion from a base64-encoded image."""
    service = OpenCVEmotionService()
    return service.process_base64_image(image_base64)
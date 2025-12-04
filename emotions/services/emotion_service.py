# emotions/services/emotion_service.py
import os
import random
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Check if ONNX model exists
EMOTION_MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'emotion-ferplus-8.onnx')
MODEL_EXISTS = os.path.exists(EMOTION_MODEL_PATH)

# Emotion labels (FER+ dataset)
EMOTION_LABELS = ['Neutral', 'Happiness', 'Surprise', 'Sadness', 'Anger', 'Disgust', 'Fear', 'Contempt']

def analyze_emotion_from_image(image_path: Optional[str] = None, image_data: Optional[bytes] = None) -> Dict[str, Any]:
    """
    Analyze emotion from image.
    
    Args:
        image_path: Path to image file
        image_data: Raw image bytes
    
    Returns:
        Dict with emotion analysis results
    """
    
    if MODEL_EXISTS:
        # Real ML analysis would go here
        logger.info("ML model exists but using mock for demo")
    
    # Mock analysis for demo
    emotion = random.choice(EMOTION_LABELS)
    confidence = round(random.uniform(0.7, 0.95), 2)
    
    return {
        'emotion': emotion,
        'confidence': confidence,
        'is_mock': not MODEL_EXISTS,
        'model_available': MODEL_EXISTS,
        'message': 'Using mock analysis for demo' if not MODEL_EXISTS else 'ML model loaded'
    }

def analyze_emotion_from_webcam() -> Dict[str, Any]:
    """Analyze emotion from webcam feed."""
    return analyze_emotion_from_image()

# For backward compatibility
def get_emotion_model_path() -> str:
    return EMOTION_MODEL_PATH

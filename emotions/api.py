import base64
import os
import uuid
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone


@csrf_exempt
def analyze_emotion(request):
    """API endpoint to accept base64 image and return detected emotion.

    Currently a placeholder that saves the image and returns a default
    "Neutral" emotion. Replace heuristics with a real model (OpenAI or
    an on-premise classifier) as needed.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        import json
        payload = json.loads(request.body.decode('utf-8'))
        image_base64 = payload.get('image_base64')
        if not image_base64:
            return JsonResponse({'error': 'image_base64 is required'}, status=400)

        # decode base64 image
        image_data = base64.b64decode(image_base64)

        media_root = getattr(settings, 'MEDIA_ROOT', None) or os.path.join(settings.BASE_DIR, 'media')
        save_dir = os.path.join(media_root, 'emotions')
        os.makedirs(save_dir, exist_ok=True)

        filename = f"emotion_{timezone.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.jpg"
        filepath = os.path.join(save_dir, filename)
        with open(filepath, 'wb') as f:
            f.write(image_data)

        # Placeholder detection logic: TODO - integrate real emotion analysis
        # For now, return a neutral result and file path for debugging.
        result = {
            'emotion': 'Neutral',
            'confidence': 0.5,
            'saved_image': f'/media/emotions/{filename}'
        }

        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

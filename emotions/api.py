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

        # Try to use local ONNX model to analyze the image if available.
        try:
            from .model import get_default_model
            model = get_default_model()
            # Ensure session loaded (tries to download model if missing)
            if model.load():
                # run prediction
                ml = model.predict(image_data)
                if ml:
                    result = {
                        'emotion': ml.get('emotion'),
                        'confidence': float(ml.get('confidence', 0.0)),
                        'saved_image': f'/media/emotions/{filename}',
                        'source': 'local'
                    }
                    return JsonResponse(result)
        except Exception:
            # model not available or failed — fall back to OpenAI or default
            pass

        # Try to use OpenAI to analyze the image if API key is configured.
        openai_key = getattr(settings, 'OPENAI_API_KEY', None)
        if openai_key:
            try:
                try:
                    from openai import OpenAI
                except Exception:
                    # older openai package fallback
                    import openai as _openai
                    OpenAI = getattr(_openai, 'OpenAI', None)

                client = OpenAI(api_key=openai_key) if OpenAI else None

                if client:
                    model = getattr(settings, 'OPENAI_EMOTION_MODEL', 'gpt-4o-mini')
                    # Build a multimodal prompt asking for a single-word emotion and confidence
                    data_uri = f"data:image/jpeg;base64,{image_base64}"
                    prompt = [
                        {
                            "role": "user",
                            "content": [
                                {"type": "input_text", "text": "Analyze the emotion on the person's face in the image provided. Respond with a JSON object exactly like: {\"emotion\": \"HAPPY\", \"confidence\": 0.92} where emotion is one word (capitalize first letter) and confidence is a number between 0 and 1. Only return the JSON object with no additional text."},
                                {"type": "input_image", "image_url": data_uri}
                            ]
                        }
                    ]

                    resp = client.responses.create(model=model, input=prompt)

                    # Extract text from response
                    text = None
                    try:
                        # new responses API structure
                        outputs = getattr(resp, 'output', None) or getattr(resp, 'outputs', None)
                        if outputs:
                            # outputs is a list; find text content
                            for out in outputs:
                                contents = out.get('content') if isinstance(out, dict) else getattr(out, 'content', None)
                                if contents:
                                    for c in contents:
                                        if c.get('type') == 'output_text' or c.get('type') == 'text' or c.get('type') == 'message':
                                            text = c.get('text') or c.get('content') or c.get('body')
                                            break
                                    if text:
                                        break
                        # fallback to top-level text
                        if not text:
                            text = getattr(resp, 'text', None) or getattr(resp, 'message', None)
                    except Exception:
                        text = None

                    if not text:
                        # As last resort, stringify response
                        try:
                            import json as _json
                            text = _json.dumps(resp)
                        except Exception:
                            text = None

                    # Try to parse JSON from the model output
                    emotion = None
                    confidence = None
                    if text:
                        import re, json as _json
                        # find first JSON object in response
                        m = re.search(r"\{.*\}", text, re.DOTALL)
                        if m:
                            try:
                                parsed = _json.loads(m.group(0))
                                emotion = parsed.get('emotion')
                                confidence = parsed.get('confidence')
                            except Exception:
                                pass

                    if emotion:
                        result = {
                            'emotion': emotion,
                            'confidence': float(confidence) if confidence is not None else 0.0,
                            'saved_image': f'/media/emotions/{filename}'
                        }
                        return JsonResponse(result)
            except Exception as e:
                # Log and continue to fallback
                try:
                    import logging
                    logging.exception('OpenAI emotion analysis failed')
                except Exception:
                    pass

        # Fallback detection logic: return neutral if OpenAI not configured or failed
        result = {
            'emotion': 'Neutral',
            'confidence': 0.5,
            'saved_image': f'/media/emotions/{filename}'
        }

        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

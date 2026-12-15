from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Recipe
from .serializers import RecipeSerializer
from .services import RecipeSuggestionService


class SuggestionsView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            emotion = (request.query_params.get('emotion') or '').strip()
            pantry_only = request.query_params.get('pantryOnly', 'false').lower() == 'true'

            if not request.user or not request.user.is_authenticated:
                # For unauthenticated users, allow simple emotion-based browsing (no pantry matching).
                qs = Recipe.objects.all()
                if emotion:
                    qs = qs.filter(emotion_tags__icontains=emotion)
                recipes = list(qs[:10])
                data = [{"recipe": RecipeSerializer(r).data, "matching_ingredients": [], "missing_ingredients": [], "match_ratio": 0, "source": "public"} for r in recipes]
                return Response({"count": len(data), "emotion": emotion or "all", "data": data}, status=status.HTTP_200_OK)

            service = RecipeSuggestionService()
            suggestions = service.get_suggestions(request.user, emotion=emotion, limit=10)

            # pantryOnly means "must have pantry matches"; service already enforces this when pantry has items.
            # If pantry is empty, be explicit.
            if not suggestions:
                from pantry.models import PantryItem
                has_pantry = PantryItem.objects.filter(user=request.user, is_available=True).exists()
                if pantry_only and not has_pantry:
                    return Response({"count": 0, "message": "Pantry is empty", "emotion": emotion or "all", "data": []}, status=status.HTTP_200_OK)
                if pantry_only and has_pantry:
                    return Response({"count": 0, "message": "No recipes found that match your pantry for this emotion", "emotion": emotion or "all", "data": []}, status=status.HTTP_200_OK)

            enriched = []
            for item in suggestions:
                recipe = item['recipe']
                enriched.append({
                    "recipe": RecipeSerializer(recipe).data,
                    "matching_ingredients": item.get("matching_ingredients", []),
                    "missing_ingredients": item.get("missing_ingredients", []),
                    "match_ratio": item.get("match_ratio", 0),
                    "source": "pantry+emotion" if (item.get("matching_ingredients") or emotion) else "recipes",
                })

            return Response({"count": len(enriched), "emotion": emotion or "all", "data": enriched}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        try:
            serializer = RecipeSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class EatOutView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            recipes = Recipe.objects.all()[:20]
            return Response({
                "count": recipes.count(),
                "message": "Eat out suggestions (placeholder)",
                "data": RecipeSerializer(recipes, many=True).data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

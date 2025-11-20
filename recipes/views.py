from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import RecipeSuggestion, Recipe, RecipeIngredient
from .serializers import RecipeSerializer
from .services import RecipeSuggestionService, EMOTION_TO_CATEGORY
from pantry.models import UserPantry, Ingredient

class SuggestionsView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            emotion = request.query_params.get('emotion', '')
            pantry_only = request.query_params.get('pantryOnly', 'false').lower() == 'true'
            # If user is authenticated, return pantry-only suggestions (no fallback)
            if request.user and request.user.is_authenticated:
                # Check user's pantry first
                pantry_ids = set(UserPantry.objects.filter(user=request.user).values_list('ingredient__id', flat=True))
                if not pantry_ids:
                    return Response({
                        "count": 0,
                        "message": "Pantry is empty",
                        "emotion": emotion or "all",
                        "data": []
                    }, status=status.HTTP_200_OK)

                service = RecipeSuggestionService()

                if pantry_only:
                    # Filter recipes strictly by pantry ingredients
                    suggestions = service.get_suggestions(request.user, emotion)
                    suggestions = [s for s in suggestions if set(s.required_ingredients).issubset(pantry_ids)]
                else:
                    suggestions = service.get_suggestions(request.user, emotion)

                # Build enriched response with matching / missing ingredients
                enriched = []
                for recipe in suggestions:
                    req_ings = RecipeIngredient.objects.filter(recipe=recipe).select_related('ingredient')
                    req_list = [ri.ingredient for ri in req_ings]
                    matching = [ing.name for ing in req_list if ing.id in pantry_ids]
                    missing = [ing.name for ing in req_list if ing.id not in pantry_ids]
                    match_ratio = (len(matching) / len(req_list)) if req_list else 0
                    rd = RecipeSerializer(recipe).data
                    enriched.append({
                        "recipe": rd,
                        "matching_ingredients": matching,
                        "missing_ingredients": missing,
                        "match_ratio": round(match_ratio, 2),
                        "source": "pantry+emotion"
                    })

                if not enriched:
                    return Response({
                        "count": 0,
                        "message": "No recipes found that can be made entirely from your pantry for this emotion",
                        "emotion": emotion or "all",
                        "data": []
                    }, status=status.HTTP_200_OK)

                return Response({
                    "count": len(enriched),
                    "emotion": emotion or "all",
                    "data": enriched,
                }, status=status.HTTP_200_OK)

            # Not authenticated: don't return emotion-only suggestions — require auth for pantry suggestions
            return Response({
                "count": 0,
                "message": "Authentication required to suggest recipes from pantry",
                "emotion": emotion or "all",
                "data": []
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        try:
            # Create new recipe
            serializer = RecipeSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AcceptSuggestionView(APIView):
    permission_classes = []

    def post(self, request, id):
        try:
            if not request.user.is_authenticated:
                return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
            
            try:
                recipe = Recipe.objects.get(id=id)
                suggestion = RecipeSuggestion.objects.create(user=request.user, recipe=recipe)
                return Response({
                    "status": "success",
                    "message": "Recipe suggestion accepted",
                    "suggestion_id": suggestion.id,
                    "recipe": RecipeSerializer(recipe).data
                }, status=status.HTTP_201_CREATED)
            except Recipe.DoesNotExist:
                return Response({"error": "Recipe not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, id):
        try:
            recipe = Recipe.objects.get(id=id)
            return Response(RecipeSerializer(recipe).data, status=status.HTTP_200_OK)
        except Recipe.DoesNotExist:
            return Response({"error": "Recipe not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class EatOutView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            # For now, return all recipes as eating options
            recipes = Recipe.objects.all()
            
            return Response({
                "count": recipes.count(),
                "message": "Eat out restaurant suggestions",
                "data": RecipeSerializer(recipes, many=True).data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
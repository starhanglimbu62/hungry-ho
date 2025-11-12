from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import RecipeSuggestion, Recipe
from .serializers import RecipeSerializer

class SuggestionsView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            emotion = request.query_params.get('emotion', '')
            
            # Get recipes from database
            recipes = Recipe.objects.all()
            
            if emotion:
                recipes = recipes.filter(mood_category=emotion)
            
            if recipes.exists():
                return Response({
                    "count": recipes.count(),
                    "emotion": emotion or "all",
                    "data": RecipeSerializer(recipes, many=True).data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    "count": 0,
                    "message": "No recipes found",
                    "emotion": emotion or "all"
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
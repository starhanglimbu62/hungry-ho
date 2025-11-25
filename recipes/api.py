from rest_framework import viewsets, filters, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Recipe
from pantry.models import Ingredient
from .serializers import RecipeListSerializer, RecipeDetailSerializer, IngredientSerializer


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all().order_by('-popularity_score')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['meal_type', 'cuisine_region', 'difficulty_level', 'recipe_type']
    search_fields = ['name_english', 'name_nepali', 'description', 'cooking_instructions']
    ordering_fields = ['popularity_score', 'calories', 'preparation_time_minutes']

    def get_serializer_class(self):
        if self.action == 'list':
            return RecipeListSerializer
        return RecipeDetailSerializer

    @action(detail=False, methods=['get'])
    def discover(self, request):
        qs = self.filter_queryset(self.get_queryset())
        serializer = RecipeListSerializer(qs[:20], many=True)
        return Response(serializer.data)


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all().order_by('name_english')
    serializer_class = IngredientSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name_english', 'name_nepali']

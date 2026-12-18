from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Recipe
from .serializers import RecipeDetailSerializer, RecipeListSerializer

try:
    from django_filters.rest_framework import DjangoFilterBackend
except Exception:  # optional dependency
    DjangoFilterBackend = None


class RecipeViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only recipe API aligned with the current Recipe model."""

    queryset = Recipe.objects.all().order_by("name")
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    if DjangoFilterBackend:
        filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        "difficulty",
        "country",
        "region",
        "is_vegetarian",
        "is_vegan",
        "is_gluten_free",
        "spice_level",
    ]
    search_fields = ["name", "description", "instructions", "emotion_tags", "meal_type", "country", "region"]
    ordering_fields = ["name", "calories", "total_time", "created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return RecipeListSerializer
        return RecipeDetailSerializer

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def discover(self, request):
        qs = self.filter_queryset(self.get_queryset())
        limit = request.query_params.get("limit")
        try:
            limit_n = max(1, min(int(limit), 50)) if limit else 20
        except ValueError:
            limit_n = 20
        serializer = RecipeListSerializer(qs[:limit_n], many=True)
        return Response(serializer.data)

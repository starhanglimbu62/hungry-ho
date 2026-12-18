from rest_framework import permissions, viewsets

from .models import GroceryList, GroceryListItem, Ingredient, PantryItem
from .serializers import (
    GroceryListItemSerializer,
    GroceryListSerializer,
    IngredientSerializer,
    PantryItemSerializer,
)


class IngredientViewSet(viewsets.ModelViewSet):
    serializer_class = IngredientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Ingredient.objects.all().order_by("name_english")


class PantryItemViewSet(viewsets.ModelViewSet):
    serializer_class = PantryItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PantryItem.objects.filter(user=self.request.user).select_related("ingredient").order_by("-last_updated")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class GroceryListViewSet(viewsets.ModelViewSet):
    serializer_class = GroceryListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GroceryList.objects.filter(user=self.request.user).prefetch_related("items__ingredient").order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class GroceryListItemViewSet(viewsets.ModelViewSet):
    serializer_class = GroceryListItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GroceryListItem.objects.filter(grocery_list__user=self.request.user).select_related("grocery_list", "ingredient")

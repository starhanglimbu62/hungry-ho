from rest_framework import viewsets, permissions
from .models import Ingredient, PantryItem, GroceryList, GroceryListItem
from .serializers import (
    IngredientSerializer,
    PantryItemSerializer,
    GroceryListSerializer,
    GroceryListItemSerializer,
)


class IngredientViewSet(viewsets.ModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    permission_classes = [permissions.IsAuthenticated]


class PantryItemViewSet(viewsets.ModelViewSet):
    queryset = PantryItem.objects.all()
    serializer_class = PantryItemSerializer
    permission_classes = [permissions.IsAuthenticated]


class GroceryListViewSet(viewsets.ModelViewSet):
    queryset = GroceryList.objects.all()
    serializer_class = GroceryListSerializer
    permission_classes = [permissions.IsAuthenticated]


class GroceryListItemViewSet(viewsets.ModelViewSet):
    queryset = GroceryListItem.objects.all()
    serializer_class = GroceryListItemSerializer
    permission_classes = [permissions.IsAuthenticated]

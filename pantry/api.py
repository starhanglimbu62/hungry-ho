from rest_framework import viewsets
from .models import Ingredient, UserPantry
from .serializers import PantryIngredientSerializer, UserPantrySerializer
from rest_framework.permissions import IsAuthenticated


class PantryIngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all().order_by('name_english')
    serializer_class = PantryIngredientSerializer


class UserPantryViewSet(viewsets.ModelViewSet):
    serializer_class = UserPantrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserPantry.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

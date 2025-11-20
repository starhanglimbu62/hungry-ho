from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import UserPantry, Ingredient
from .serializers import UserPantrySerializer

class PantryItemsView(generics.ListCreateAPIView):
    serializer_class = UserPantrySerializer
    permission_classes = []

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return UserPantry.objects.filter(user=self.request.user)
        return UserPantry.objects.all()

    def get(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            if queryset.exists():
                return Response({
                    "count": queryset.count(),
                    "data": UserPantrySerializer(queryset, many=True).data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    "count": 0,
                    "message": "No pantry items yet",
                    "data": []
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)

    def post(self, request, *args, **kwargs):
        try:
            if not request.user.is_authenticated:
                return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
            return super().post(request, *args, **kwargs)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ShoppingListView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            if request.user.is_authenticated:
                low_stock = UserPantry.objects.filter(user=request.user, quantity__lt=1)
                items = [item.ingredient.name for item in low_stock]
                return Response({
                    "status": "success",
                    "user": request.user.username,
                    "count": len(items),
                    "shopping_list": items
                }, status=status.HTTP_200_OK)
            else:
                low_stock = UserPantry.objects.filter(quantity__lt=1)
                items = [item.ingredient.name for item in low_stock]
                return Response({
                    "status": "success",
                    "count": len(items),
                    "shopping_list": items
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        try:
            if not request.user.is_authenticated:
                return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
            
            ingredient_name = request.data.get('ingredient')
            quantity = request.data.get('quantity', 0)
            
            if ingredient_name:
                ingredient, created = Ingredient.objects.get_or_create(
                    name=ingredient_name,
                    defaults={'nutrition_data': {}}
                )
                pantry_item = UserPantry.objects.create(
                    user=request.user,
                    ingredient=ingredient,
                    quantity=quantity
                )
                return Response(UserPantrySerializer(pantry_item).data, status=status.HTTP_201_CREATED)
            return Response({"error": "ingredient name required"}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
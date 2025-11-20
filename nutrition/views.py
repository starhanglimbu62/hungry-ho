from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from recipes.models import RecipeSuggestion
from .models import MealPlan
from .serializers import MealPlanSerializer

class TrackingView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            if request.user.is_authenticated:
                suggestions = RecipeSuggestion.objects.filter(user=request.user)
                total_calories = sum(s.recipe.calories for s in suggestions) if suggestions.exists() else 0
                
                return Response({
                    "status": "success",
                    "user": request.user.username,
                    "meals_tracked": suggestions.count(),
                    "calories": total_calories,
                    "date": "2025-11-12"
                }, status=status.HTTP_200_OK)
            else:
                suggestions = RecipeSuggestion.objects.all()
                total_calories = sum(s.recipe.calories for s in suggestions) if suggestions.exists() else 0
                
                return Response({
                    "status": "success",
                    "meals_tracked": suggestions.count(),
                    "calories": total_calories,
                    "date": "2025-11-12"
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        try:
            if not request.user.is_authenticated:
                return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
            
            # Log meal tracking
            return Response({
                "status": "success",
                "message": "Meal tracked",
                "data": request.data
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class MealPlansView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            if request.user.is_authenticated:
                plans = MealPlan.objects.filter(user=request.user)
                return Response({
                    "status": "success",
                    "user": request.user.username,
                    "count": plans.count(),
                    "data": MealPlanSerializer(plans, many=True).data
                }, status=status.HTTP_200_OK)
            else:
                plans = MealPlan.objects.all()
                return Response({
                    "status": "success",
                    "count": plans.count(),
                    "data": MealPlanSerializer(plans, many=True).data
                }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        try:
            if not request.user.is_authenticated:
                return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
            
            serializer = MealPlanSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(user=request.user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
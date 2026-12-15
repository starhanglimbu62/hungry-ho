from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import MealPlan
from .serializers import MealPlanSerializer


class TrackingView(APIView):
    permission_classes = []

    def get(self, request):
        """Basic nutrition tracking summary placeholder (refactored to avoid stale model deps)."""
        if not request.user or not request.user.is_authenticated:
            return Response({
                "status": "success",
                "meals_tracked": 0,
                "calories": 0,
                "message": "Authenticate to see personal tracking data.",
            }, status=status.HTTP_200_OK)

        # Placeholder summary until a dedicated meal-consumption log is implemented.
        active_plans = MealPlan.objects.filter(user=request.user, is_active=True).count()
        return Response({
            "status": "success",
            "user": request.user.username,
            "active_meal_plans": active_plans,
            "meals_tracked": 0,
            "calories": 0,
        }, status=status.HTTP_200_OK)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            "status": "success",
            "message": "Meal tracking endpoint is not fully implemented yet.",
            "data": request.data,
        }, status=status.HTTP_202_ACCEPTED)


class MealPlansView(APIView):
    permission_classes = []

    def get(self, request):
        if request.user.is_authenticated:
            plans = MealPlan.objects.filter(user=request.user)
        else:
            plans = MealPlan.objects.none()
        return Response({
            "status": "success",
            "count": plans.count(),
            "data": MealPlanSerializer(plans, many=True).data
        }, status=status.HTTP_200_OK)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = MealPlanSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

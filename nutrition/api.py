from rest_framework import viewsets, permissions, serializers, status
from rest_framework.decorators import action
from rest_framework.response import Response
from datetime import datetime, date

from .models import MealPlan, MealPlanDay, Meal
from .services.mealplan_generator import MealPlanGenerator


class RecipeSimpleSerializer(serializers.Serializer):
    """Lightweight recipe serializer for meal plan responses."""
    id = serializers.IntegerField()
    name_english = serializers.CharField()
    slug = serializers.CharField()
    calories = serializers.IntegerField(required=False)


class MealSerializer(serializers.ModelSerializer):
    recipe = RecipeSimpleSerializer(read_only=True)

    class Meta:
        model = Meal
        fields = ['id', 'meal_type', 'recipe', 'created_at']


class MealPlanDaySerializer(serializers.ModelSerializer):
    meals = MealSerializer(many=True, read_only=True)

    class Meta:
        model = MealPlanDay
        fields = ['id', 'date', 'meals']


class MealPlanSerializer(serializers.ModelSerializer):
    days = MealPlanDaySerializer(many=True, read_only=True)

    class Meta:
        model = MealPlan
        fields = ['id', 'user', 'created_at', 'days']


class MealPlanViewSet(viewsets.ModelViewSet):
    queryset = MealPlan.objects.all()
    serializer_class = MealPlanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Only return meal plans for the authenticated user."""
        return MealPlan.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=False, methods=['post'], url_path='generate')
    def generate(self, request):
        """Generate and persist a meal plan for the authenticated user.

        Expected JSON body:
        {
            "start_date": "YYYY-MM-DD" (optional, defaults to today),
            "days": 7,
            "meals_per_day": 3
        }

        Returns the created MealPlan with full details.
        """
        user = request.user
        start_date_str = request.data.get('start_date')
        days = int(request.data.get('days', 7))
        meals_per_day = int(request.data.get('meals_per_day', 3))

        # Validate and parse start_date
        try:
            if start_date_str:
                start_date = datetime.fromisoformat(start_date_str).date()
            else:
                start_date = date.today()
        except (ValueError, TypeError):
            return Response(
                {'detail': 'Invalid start_date. Use YYYY-MM-DD format.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate parameters
        if days < 1 or days > 30:
            return Response(
                {'detail': 'Days must be between 1 and 30.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if meals_per_day < 1 or meals_per_day > 5:
            return Response(
                {'detail': 'Meals per day must be between 1 and 5.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Generate meal plan with persistence
        generator = MealPlanGenerator(user=user)
        result = generator.generate(
            start_date=start_date,
            days=days,
            meals_per_day=meals_per_day,
            persist=True
        )

        # Retrieve and serialize the created MealPlan
        if result['mealplan_id']:
            mealplan = MealPlan.objects.get(id=result['mealplan_id'])
            serializer = self.get_serializer(mealplan)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'detail': 'Failed to generate meal plan.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MealPlanDayViewSet(viewsets.ModelViewSet):
    queryset = MealPlanDay.objects.all()
    serializer_class = MealPlanDaySerializer
    permission_classes = [permissions.IsAuthenticated]


class MealViewSet(viewsets.ModelViewSet):
    queryset = Meal.objects.all()
    serializer_class = MealSerializer
    permission_classes = [permissions.IsAuthenticated]

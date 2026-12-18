from datetime import datetime, date
import csv
import io

from django.http import HttpResponse
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from recipes.models import Recipe
from .models import Meal, MealPlan, MealPlanDay
from .services.mealplan_generator import MealPlanGenerator


class RecipeSimpleSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    calories = serializers.IntegerField(required=False)
    total_time = serializers.IntegerField(required=False)


class MealSerializer(serializers.ModelSerializer):
    recipe = serializers.PrimaryKeyRelatedField(queryset=Recipe.objects.all())

    class Meta:
        model = Meal
        fields = ["id", "meal_plan_day", "meal_type", "recipe", "order", "created_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["recipe"] = RecipeSimpleSerializer(instance.recipe).data if instance.recipe_id else None
        return data


class MealPlanDaySerializer(serializers.ModelSerializer):
    meals = MealSerializer(many=True, read_only=True)

    class Meta:
        model = MealPlanDay
        fields = ["id", "meal_plan", "date", "day_number", "meals"]


class MealPlanSerializer(serializers.ModelSerializer):
    days = MealPlanDaySerializer(many=True, read_only=True)

    class Meta:
        model = MealPlan
        fields = ["id", "user", "name", "start_date", "end_date", "created_at", "days"]
        read_only_fields = ["user", "created_at"]


def _parse_generate_request(data):
    start_date_str = data.get("start_date")
    try:
        start_date = datetime.fromisoformat(start_date_str).date() if start_date_str else date.today()
    except (ValueError, TypeError):
        return None, Response({"detail": "Invalid start_date. Use YYYY-MM-DD format."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        days = int(data.get("days", 7))
        meals_per_day = int(data.get("meals_per_day", 3))
    except (TypeError, ValueError):
        return None, Response({"detail": "days and meals_per_day must be integers."}, status=status.HTTP_400_BAD_REQUEST)

    if days < 1 or days > 30:
        return None, Response({"detail": "Days must be between 1 and 30."}, status=status.HTTP_400_BAD_REQUEST)
    if meals_per_day < 1 or meals_per_day > 5:
        return None, Response({"detail": "Meals per day must be between 1 and 5."}, status=status.HTTP_400_BAD_REQUEST)

    return {"start_date": start_date, "days": days, "meals_per_day": meals_per_day}, None


def _plan_payload(result, mealplan):
    plan = []
    for day in result.get("plan", []):
        plan.append({
            "date": day["date"].isoformat() if hasattr(day["date"], "isoformat") else str(day["date"]),
            "meals": [
                {
                    "meal_type": m["meal_type"],
                    "recipe": {
                        "id": m["recipe"].id,
                        "name": m["recipe"].name,
                        "calories": m["recipe"].calories,
                        "total_time": m["recipe"].total_time,
                    },
                }
                for m in day.get("meals", [])
                if m.get("recipe")
            ],
        })

    shopping = {}
    for day in result.get("plan", []):
        for m in day.get("meals", []):
            recipe = m.get("recipe")
            if not recipe:
                continue
            for ing in recipe.ingredients.all():
                name = (ing.name or "").strip()
                if name:
                    shopping[name] = shopping.get(name, 0) + 1

    payload = {"plan": plan, "shopping_list": shopping}
    if mealplan is not None:
        payload["mealplan_id"] = mealplan.id
        payload["id"] = mealplan.id
        payload["name"] = mealplan.name
        payload["start_date"] = mealplan.start_date
        payload["end_date"] = mealplan.end_date
        payload["days"] = MealPlanDaySerializer(
            mealplan.days.prefetch_related("meals__recipe").all(), many=True
        ).data
    return payload


def _generate_for_user(user, data, persist=True):
    params, error_response = _parse_generate_request(data)
    if error_response:
        return None, error_response
    generator = MealPlanGenerator(user=user)
    result = generator.generate(
        start_date=params["start_date"],
        days=params["days"],
        meals_per_day=params["meals_per_day"],
        persist=persist,
    )
    mealplan = MealPlan.objects.filter(id=result["mealplan_id"]).first() if result.get("mealplan_id") else None
    return _plan_payload(result, mealplan), None


class MealPlanViewSet(viewsets.ModelViewSet):
    serializer_class = MealPlanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MealPlan.objects.filter(user=self.request.user).order_by("-created_at").prefetch_related("days__meals__recipe")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
        payload, error_response = _generate_for_user(request.user, request.data, persist=True)
        if error_response:
            return error_response
        return Response(payload, status=status.HTTP_201_CREATED)


class MealPlanDayViewSet(viewsets.ModelViewSet):
    serializer_class = MealPlanDaySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MealPlanDay.objects.filter(meal_plan__user=self.request.user).select_related("meal_plan").prefetch_related("meals__recipe").order_by("date")

    def perform_create(self, serializer):
        meal_plan = serializer.validated_data.get("meal_plan")
        if meal_plan and meal_plan.user_id != self.request.user.id:
            raise permissions.PermissionDenied("Cannot add days to another user's meal plan.")
        serializer.save()


class MealViewSet(viewsets.ModelViewSet):
    serializer_class = MealSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Meal.objects.filter(meal_plan_day__meal_plan__user=self.request.user).select_related("recipe", "meal_plan_day", "meal_plan_day__meal_plan").order_by("meal_plan_day__date", "order")

    def perform_create(self, serializer):
        day = serializer.validated_data.get("meal_plan_day")
        if day and day.meal_plan.user_id != self.request.user.id:
            raise permissions.PermissionDenied("Cannot add meals to another user's plan.")
        serializer.save()


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_meal_plan(request):
    payload, error_response = _generate_for_user(request.user, request.data, persist=True)
    if error_response:
        return error_response
    return Response(payload, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def export_shopping_csv(request):
    payload, error_response = _generate_for_user(request.user, request.data, persist=False)
    if error_response:
        return error_response

    shopping = payload.get("shopping_list", {})
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["ingredient", "count"])
    for name, count in sorted(shopping.items()):
        writer.writerow([name, count])

    response = HttpResponse(buffer.getvalue(), content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="shopping_list.csv"'
    return response

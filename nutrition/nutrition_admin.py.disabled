from django.contrib import admin
from .models import MealPlan, MealPlanDay, Meal


class MealPlanDayInline(admin.TabularInline):
	model = MealPlanDay
	extra = 0


class MealInline(admin.TabularInline):
	model = Meal
	extra = 0


@admin.register(MealPlan)
class MealPlanAdmin(admin.ModelAdmin):
	list_display = ('name', 'user', 'start_date', 'end_date', 'is_active')
	search_fields = ('name', 'user__username')
	inlines = [MealPlanDayInline]


@admin.register(MealPlanDay)
class MealPlanDayAdmin(admin.ModelAdmin):
	list_display = ('meal_plan', 'date', 'day_number', 'total_calories')
	inlines = [MealInline]


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
	list_display = ('meal_plan_day', 'recipe', 'meal_type', 'servings_multiplier', 'is_completed')
	list_filter = ('meal_type', 'is_completed')

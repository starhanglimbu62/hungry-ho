from django.contrib import admin
from .models import DailyLog, FoodLog, ProgressPhoto, Measurement


@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
	list_display = ('user', 'date', 'morning_weight_kg', 'total_calories_consumed')
	search_fields = ('user__username',)
	list_filter = ('date',)


@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
	list_display = ('user', 'logged_at', 'meal_type', 'recipe', 'calories')
	list_filter = ('meal_type',)
	search_fields = ('user__username', 'food_name')


@admin.register(ProgressPhoto)
class ProgressPhotoAdmin(admin.ModelAdmin):
	list_display = ('user', 'taken_at', 'photo_type', 'weight_kg')
	search_fields = ('user__username',)


@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
	list_display = ('user', 'measured_at', 'waist_cm', 'hips_cm')
	search_fields = ('user__username',)

from django.urls import path
from .views import TrackingView, MealPlansView
from django.http import JsonResponse

def nutrition_root(request):
    return JsonResponse({
        'message': 'Nutrition API',
        'endpoints': {
            'tracking': 'tracking/',
            'meal_plans': 'meal-plans/',
        }
    })

urlpatterns = [
    path('', nutrition_root, name='nutrition_root'),
    path('tracking/', TrackingView.as_view()),
    path('meal-plans/', MealPlansView.as_view()),
]
"""
URL configuration for hungryho project - Standalone Web App Mode
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .views import user_dashboard
from emotions.api import analyze_emotion

from rest_framework import routers
from pantry.api import IngredientViewSet, PantryItemViewSet, GroceryListViewSet, GroceryListItemViewSet
from recipes.api import RecipeViewSet
from nutrition.api import MealPlanViewSet, MealPlanDayViewSet, MealViewSet
from nutrition_tracker.api import DailyLogViewSet, FoodLogViewSet, ProgressPhotoViewSet, MeasurementViewSet
from users.api import UserProfileViewSet
from users.api import EmailConfirmAPIView, GoogleSignInAPIView, FacebookSignInAPIView, RegisterAPIView

router = routers.DefaultRouter()
router.register(r'users', UserProfileViewSet, basename='user-profile')
router.register(r'ingredients', IngredientViewSet, basename='ingredient')
router.register(r'pantry-items', PantryItemViewSet, basename='pantryitem')
router.register(r'grocery-lists', GroceryListViewSet, basename='grocerylist')
router.register(r'grocery-items', GroceryListItemViewSet, basename='groceryitem')
router.register(r'recipes', RecipeViewSet, basename='recipe')
router.register(r'mealplans', MealPlanViewSet, basename='mealplan')
router.register(r'mealplan-days', MealPlanDayViewSet, basename='mealplanday')
router.register(r'meals', MealViewSet, basename='meal')
router.register(r'daily-logs', DailyLogViewSet, basename='dailylog')
router.register(r'food-logs', FoodLogViewSet, basename='foodlog')
router.register(r'progress-photos', ProgressPhotoViewSet, basename='progressphoto')
router.register(r'measurements', MeasurementViewSet, basename='measurement')

urlpatterns = [
    # Home
    path('', views.index, name='home'),
    
    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('onboard/', views.onboard, name='onboard'),
    
    # Emotions
    path('emotions/', views.emotions, name='emotions'),
    path('emotions/add/', views.add_emotion, name='add_emotion'),
    path('emotions/history/', views.emotion_history, name='emotion_history'),
    # direct capture URL for convenience / backward compatibility
    path('emotion_capture/', views.emotion_capture, name='emotion_capture'),
    path('emotions/capture/', views.emotion_capture, name='emotion_capture_alt'),
    
    # Recipes
    path('recipes/', views.recipes, name='recipes'),
    path('recipes/add/', views.add_recipe, name='add_recipe'),
    path('recipes/view/<int:id>/', views.view_recipe, name='view_recipe'),
        path('recipes/meal/<str:meal_id>/', views.view_meal, name='view_meal'),
    path('recipes/suggestions/', views.recipe_suggestions, name='recipe_suggestions'),
    
    # Pantry
    path('pantry/', views.pantry, name='pantry'),
    path('pantry/add/', views.add_pantry_item, name='add_pantry_item'),
    path('pantry/remove/<int:id>/', views.remove_pantry_item, name='remove_pantry_item'),
    path('shopping/', views.shopping_list, name='shopping_list'),
    
    # Nutrition
    path('nutrition/', views.nutrition, name='nutrition'),
    path('nutrition/track/', views.track_meal, name='track_meal'),
    path('nutrition/mealplans/', views.meal_plans, name='meal_plans'),
    
    # Admin
    path('admin/', admin.site.urls),
    # Health check for mobile apps and uptime probes
    path('api/ping/', views.api_ping, name='api_ping'),
    # Emotion analyze API (web)
    path('api/emotions/analyze/', analyze_emotion, name='api_emotions_analyze'),
    path('dashboard/', user_dashboard, name='user_dashboard'),
    # API router
    path('api/', include(router.urls)),
    # Auth helpers: email confirmation and OAuth sign-in
    path('api/auth/confirm-email/', EmailConfirmAPIView.as_view(), name='api-confirm-email'),
    path('api/auth/google/', GoogleSignInAPIView.as_view(), name='api-google-signin'),
    path('api/auth/facebook/', FacebookSignInAPIView.as_view(), name='api-facebook-signin'),
    path('api/auth/register/', RegisterAPIView.as_view(), name='api-register'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
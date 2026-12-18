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
from nutrition.api import export_shopping_csv, generate_meal_plan

from rest_framework import routers
from pantry.api import IngredientViewSet, PantryItemViewSet, GroceryListViewSet, GroceryListItemViewSet
from recipes.api import RecipeViewSet
from recipes.views import SuggestionsView as RecipeSuggestionsAPIView, EatOutView as RecipeEatOutAPIView
from nutrition.api import MealPlanViewSet, MealPlanDayViewSet, MealViewSet
from users.api import (
    UserProfileAPIView,
    OnboardAPIView,
    CalculateMacrosAPIView,
    ValidatePreferencesAPIView,
    EmailConfirmAPIView,
    GoogleSignInAPIView,
    FacebookSignInAPIView,
    RegisterAPIView,
)

router = routers.DefaultRouter()
router.register(r'ingredients', IngredientViewSet, basename='ingredient')
router.register(r'pantry-items', PantryItemViewSet, basename='pantryitem')
router.register(r'grocery-lists', GroceryListViewSet, basename='grocerylist')
router.register(r'grocery-items', GroceryListItemViewSet, basename='groceryitem')
router.register(r'recipes', RecipeViewSet, basename='recipe')
router.register(r'mealplans', MealPlanViewSet, basename='mealplan')
router.register(r'mealplan-days', MealPlanDayViewSet, basename='mealplanday')
router.register(r'meals', MealViewSet, basename='meal')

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
    path('recipes/saved/', views.saved_recipes, name='saved_recipes'),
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
    path('meal-planner/', views.meal_planner, name='meal_planner'),
    
    # Admin
    path('admin/', admin.site.urls),
    # Health check for mobile apps and uptime probes
    path('api/ping/', views.api_ping, name='api_ping'),
    # Emotion analyze API (web)
    path('api/emotions/analyze/', analyze_emotion, name='api_emotions_analyze'),
    path('dashboard/', user_dashboard, name='user_dashboard'),

    # App-level API compatibility endpoints (must come before router includes)
    path('api/recipes/suggestions/', RecipeSuggestionsAPIView.as_view(), name='api-recipe-suggestions'),
    path('api/recipes/eat-out/', RecipeEatOutAPIView.as_view(), name='api-recipe-eat-out'),
    path('api/v1/recipes/suggestions/', RecipeSuggestionsAPIView.as_view(), name='api-v1-recipe-suggestions'),
    path('api/v1/recipes/eat-out/', RecipeEatOutAPIView.as_view(), name='api-v1-recipe-eat-out'),

    # API router (primary + v1 compatibility alias)
    path('api/', include(router.urls)),
    path('api/v1/', include((router.urls, 'api_v1'))),

    # API endpoints expected by web/mobile clients
    path('api/users/profile/', UserProfileAPIView.as_view(), name='api-user-profile'),
    path('api/users/onboard/', OnboardAPIView.as_view(), name='api-user-onboard'),
    path('api/users/calculate-macros/', CalculateMacrosAPIView.as_view(), name='api-user-calculate-macros'),
    path('api/users/validate-preferences/', ValidatePreferencesAPIView.as_view(), name='api-user-validate-preferences'),
    path('api/v1/users/profile/', UserProfileAPIView.as_view(), name='api-v1-user-profile'),
    path('api/v1/users/onboard/', OnboardAPIView.as_view(), name='api-v1-user-onboard'),
    path('api/v1/users/calculate-macros/', CalculateMacrosAPIView.as_view(), name='api-v1-user-calculate-macros'),
    path('api/v1/users/validate-preferences/', ValidatePreferencesAPIView.as_view(), name='api-v1-user-validate-preferences'),

    # Meal plan generator compatibility endpoints
    path('api/meal-plans/generate/', generate_meal_plan, name='api-mealplan-generate'),
    path('api/meal-plans/export-shopping-csv/', export_shopping_csv, name='api-mealplan-export-csv'),
    path('api/v1/meal-plans/generate/', generate_meal_plan, name='api-v1-mealplan-generate'),
    path('api/v1/meal-plans/export-shopping-csv/', export_shopping_csv, name='api-v1-mealplan-export-csv'),

    # Auth helpers: email confirmation and OAuth sign-in
    path('api/auth/confirm-email/', EmailConfirmAPIView.as_view(), name='api-confirm-email'),
    path('api/auth/google/', GoogleSignInAPIView.as_view(), name='api-google-signin'),
    path('api/auth/facebook/', FacebookSignInAPIView.as_view(), name='api-facebook-signin'),
    path('api/auth/register/', RegisterAPIView.as_view(), name='api-register'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



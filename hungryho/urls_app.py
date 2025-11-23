# urls.py - Main app routing (without API)
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from . import views
from rest_framework.routers import DefaultRouter

# Register API routers
from recipes.api import RecipeViewSet, IngredientViewSet
from pantry.api import PantryIngredientViewSet, UserPantryViewSet
from nutrition.api import generate_meal_plan, export_shopping_csv
from emotions.api import analyze_emotion

router = DefaultRouter()
router.register(r'recipes', RecipeViewSet, basename='recipe')
router.register(r'ingredients', IngredientViewSet, basename='ingredient')
router.register(r'pantry-ingredients', PantryIngredientViewSet, basename='pantry-ingredient')
router.register(r'pantry', UserPantryViewSet, basename='user-pantry')

urlpatterns = [
    # Home
    path('', views.index, name='home'),
    
    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    
    # Emotions
    path('emotions/', views.emotions, name='emotions'),
    path('emotions/add/', views.add_emotion, name='add_emotion'),
    path('emotions/history/', views.emotion_history, name='emotion_history'),
    path('emotions/capture/', views.emotion_capture, name='emotion_capture'),
    # API endpoints
    path('api/emotions/analyze/', analyze_emotion, name='api_emotions_analyze'),
    path('api/v1/', include((router.urls, 'api'))),
    path('api/v1/meal-plans/generate/', generate_meal_plan, name='generate_meal_plan'),
    path('api/v1/meal-plans/export-shopping-csv/', export_shopping_csv, name='export_shopping_csv'),
    
    # Recipes
    path('recipes/', views.recipes, name='recipes'),
    path('recipes/add/', views.add_recipe, name='add_recipe'),
    path('recipes/view/<int:id>/', views.view_recipe, name='view_recipe'),
    path('recipes/suggestions/', views.recipe_suggestions, name='recipe_suggestions'),
    
    # Pantry
    path('pantry/', views.pantry, name='pantry'),
    path('pantry/add/', views.add_pantry_item, name='add_pantry_item'),
    path('pantry/remove/<int:id>/', views.remove_pantry_item, name='remove_pantry_item'),
    path('shopping/', views.shopping_list, name='shopping_list'),
    # Meal Planner (web UI)
    path('meal-planner/', views.meal_planner, name='meal_planner'),
    
    # Nutrition
    path('nutrition/', views.nutrition, name='nutrition'),
    path('nutrition/track/', views.track_meal, name='track_meal'),
    path('nutrition/mealplans/', views.meal_plans, name='meal_plans'),
    
    # Admin
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

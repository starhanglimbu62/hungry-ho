"""
URL configuration for hungryho project - Standalone Web App Mode
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .views import user_dashboard
from emotions.api import analyze_emotion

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
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
from django.urls import path
from .views import SuggestionsView, EatOutView
from django.http import JsonResponse

def recipes_root(request):
    return JsonResponse({
        'message': 'Recipes API',
        'endpoints': {
            'suggestions': 'suggestions/?emotion=happy&pantryOnly=false',
            'eat_out': 'eat-out/',
        }
    })

urlpatterns = [
    path('', recipes_root, name='recipes_root'),
    path('suggestions/', SuggestionsView.as_view(), name='recipe_suggestions_api'),
    path('eat-out/', EatOutView.as_view(), name='recipe_eat_out_api'),
]

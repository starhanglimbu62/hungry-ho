from django.urls import path
from .views import SuggestionsView, AcceptSuggestionView, EatOutView
from django.http import JsonResponse

def recipes_root(request):
    return JsonResponse({
        'message': 'Recipes API',
        'endpoints': {
            'suggestions': 'suggestions/',
            'eat_out': 'eat-out/',
        }
    })

urlpatterns = [
    path('', recipes_root, name='recipes_root'),
    path('suggestions/', SuggestionsView.as_view()),
    path('suggestions/<int:id>/accept/', AcceptSuggestionView.as_view()),
    path('eat-out/', EatOutView.as_view()),
]
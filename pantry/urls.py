from django.urls import path
from .views import PantryItemsView, ShoppingListView
from django.http import JsonResponse

def pantry_root(request):
    return JsonResponse({
        'message': 'Pantry API',
        'endpoints': {
            'items': 'items/',
            'shopping_list': 'shopping-list/',
        }
    })

urlpatterns = [
    path('', pantry_root, name='pantry_root'),
    path('items/', PantryItemsView.as_view()),
    path('shopping-list/', ShoppingListView.as_view()),
]
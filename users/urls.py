from django.urls import path
from .views import RegisterView, ProfileView
from django.http import JsonResponse

def auth_root(request):
    return JsonResponse({
        'message': 'Authentication API',
        'endpoints': {
            'register': 'register/',
            'profile': 'profile/',
        }
    })

urlpatterns = [
    path('', auth_root, name='auth_root'),
    path('register/', RegisterView.as_view()),
    path('profile/', ProfileView.as_view()),
]
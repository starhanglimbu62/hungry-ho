from django.urls import path
from .views import AnalyzeView, HistoryView
from django.http import JsonResponse

def emotions_root(request):
    return JsonResponse({
        'message': 'Emotions API',
        'endpoints': {
            'analyze': 'analyze/',
            'history': 'history/',
        }
    })

urlpatterns = [
    path('', emotions_root, name='emotions_root'),
    path('analyze/', AnalyzeView.as_view()),
    path('history/', HistoryView.as_view()),
]
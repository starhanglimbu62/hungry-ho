from django.conf import settings


def google_client_id(request):
    """Expose GOOGLE_CLIENT_ID to templates."""
    return {'GOOGLE_CLIENT_ID': getattr(settings, 'GOOGLE_CLIENT_ID', '')}

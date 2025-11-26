from django.core import signing
from django.conf import settings
from django.urls import reverse
from django.core.mail import send_mail
from django.utils.http import urlencode

SIGNER_SALT = 'users.email.confirmation'


def generate_email_token(user):
    """Return a signed token for email confirmation containing user id."""
    payload = {'user_id': user.id}
    token = signing.dumps(payload, salt=SIGNER_SALT)
    return token


def verify_email_token(token, max_age=60 * 60 * 24):
    """Verify token and return payload or raise signing.BadSignature/SignatureExpired."""
    try:
        payload = signing.loads(token, salt=SIGNER_SALT, max_age=max_age)
        return payload
    except Exception:
        raise


def send_confirmation_email(request, user):
    """Send an email confirmation link to the user.

    Uses Django's `send_mail`. In DEBUG this will print to console if
    `EMAIL_BACKEND` is configured as console backend.
    """
    token = generate_email_token(user)
    # Build absolute URL to confirmation endpoint
    # This endpoint will be implemented in users.api.EmailConfirmAPIView
    path = reverse('api-confirm-email')
    query = urlencode({'token': token})
    confirm_url = request.build_absolute_uri(f"{path}?{query}")

    subject = 'Confirm your Hungry Ho account'
    message = (
        f'Hi {user.username},\n\n'
        f'Thank you for signing up for Hungry Ho. Please confirm your email by clicking the link below:\n\n'
        f'{confirm_url}\n\n'
        'If you did not sign up, you can ignore this message.\n\n'
        '— Hungry Ho Team'
    )

    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@hungryho.local')
    recipient_list = [user.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=True)

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


class Command(BaseCommand):
    help = (
        'Create a superuser (or upgrade an existing user with the same email). '
        'This avoids UNIQUE constraint errors when an account already exists with the provided email.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--username', help='Username for the superuser', required=False)
        parser.add_argument('--email', help='Email for the superuser', required=True)
        parser.add_argument('--password', help='Password for the superuser', required=False)

    def handle(self, *args, **options):
        email = options.get('email')
        username = options.get('username') or email.split('@')[0]
        password = options.get('password')

        if not email:
            raise CommandError('Please provide --email <email>')

        with transaction.atomic():
            user_qs = User.objects.filter(email=email)
            if user_qs.exists():
                user = user_qs.first()
                self.stdout.write(self.style.WARNING(f'User with email {email} already exists (username={user.username}). Upgrading to superuser / staff.'))
                user.is_superuser = True
                user.is_staff = True
                if password:
                    user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Updated existing user {user.username} -> is_superuser/is_staff True'))
                return

            # ensure username unique
            orig_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{orig_username}{counter}"
                counter += 1

            # create new superuser
            user = User.objects.create_user(username=username, email=email, password=password or None)
            user.is_superuser = True
            user.is_staff = True
            if password is None:
                # mark as unusable so admin must set password later
                user.set_unusable_password()
            user.save()

            self.stdout.write(self.style.SUCCESS(f'Created superuser {username} ({email}).'))
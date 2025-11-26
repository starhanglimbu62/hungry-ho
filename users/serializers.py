from rest_framework import serializers
from .models import User, UserProfile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        # Create user as inactive and send confirmation when possible
        request = self.context.get('request')
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
        # mark inactive until email confirmed
        user.is_active = False
        user.save()
        UserProfile.objects.create(user=user)
        try:
            if request is not None:
                # send confirmation email in background (fail silently)
                from .utils import send_confirmation_email
                send_confirmation_email(request, user)
        except Exception:
            pass
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'
from rest_framework import serializers
from .models import UserPantry

class UserPantrySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPantry
        fields = '__all__'
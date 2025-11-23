from rest_framework import serializers
from .models import Ingredient, UserPantry


class PantryIngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = '__all__'


class UserPantrySerializer(serializers.ModelSerializer):
    ingredient = PantryIngredientSerializer(read_only=True)

    class Meta:
        model = UserPantry
        fields = ['id', 'ingredient', 'quantity', 'expiry']
from rest_framework import serializers
from .models import UserPantry

class UserPantrySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPantry
        fields = '__all__'
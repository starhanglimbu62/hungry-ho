from rest_framework import serializers

from .models import GroceryList, GroceryListItem, Ingredient, PantryItem


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = "__all__"


class PantryItemSerializer(serializers.ModelSerializer):
    ingredient_detail = IngredientSerializer(source="ingredient", read_only=True)

    class Meta:
        model = PantryItem
        fields = "__all__"
        read_only_fields = ["user", "created_at", "last_updated"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["ingredient_detail"] = IngredientSerializer(instance.ingredient).data if instance.ingredient_id else None
        return data


class GroceryListItemSerializer(serializers.ModelSerializer):
    ingredient_detail = IngredientSerializer(source="ingredient", read_only=True)

    class Meta:
        model = GroceryListItem
        fields = "__all__"
        read_only_fields = ["created_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["ingredient_detail"] = IngredientSerializer(instance.ingredient).data if instance.ingredient_id else None
        return data


class GroceryListSerializer(serializers.ModelSerializer):
    items = GroceryListItemSerializer(many=True, read_only=True)

    class Meta:
        model = GroceryList
        fields = "__all__"
        read_only_fields = ["user", "created_at", "updated_at"]

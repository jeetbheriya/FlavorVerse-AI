from rest_framework import serializers
from .models import Recipe

class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = ['id', 'name', 'ingredients', 'method', 'type', 'preparation_time', 'cuisine', 'main_ingredient', 'image', 'description']
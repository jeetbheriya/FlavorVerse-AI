from django import forms
from .models import Recipe

class RecipeForm(forms.ModelForm):
    # This line overrides the field to be a CharField, which will render as a text input.
    # The max_length should match the one defined in your Recipe model.
    # main_ingredient = forms.CharField(max_length=100, label='Main Ingredient')

    class Meta:
        model = Recipe
        fields = [
            'name',
            'ingredients',
            'method',
            'type',
            'preparation_time',
            'cuisine',
            'main_ingredient',
            'image',
            'description'
        ]
        widgets = {
            'ingredients': forms.Textarea(attrs={'rows': 4, 'cols': 50}),
            'method': forms.Textarea(attrs={'rows': 8, 'cols': 50}),
            'description': forms.Textarea(attrs={'rows': 4, 'cols': 50}),
        }
        help_texts = {
            'preparation_time': 'Preparation time in minutes',
            'ingredients': 'List ingredients separated by commas or newlines.',
            'method': 'Describe cooking steps in detail.',
        }
        labels = {
            'name': 'Recipe Name',
            'ingredients': 'Ingredients',
            'method': 'Instructions',
            'type': 'Recipe Type (e.g., Dessert, Main Course)',
            'preparation_time': 'Prep Time (minutes)',
            'cuisine': 'Cuisine (e.g., Italian, Mexican)',
            'main_ingredient': 'Main Ingredient',
            'image': 'Recipe Image (Optional)',
            'description': 'Description (Optional)',
        }
        error_messages = {
            'name': {
                'max_length': "Recipe name is too long.",
                'required': "Please enter a recipe name."
            },
            'ingredients': {
                'required': "Please enter the ingredients."
            }
        }
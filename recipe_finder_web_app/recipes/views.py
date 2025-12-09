from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect
from .models import Recipe
from .forms import RecipeForm  # Create a forms.py file with RecipeForm

def list_recipes(request):
    recipes = Recipe.objects.all()
    return render(request, 'recipes/recipe_list.html', {'recipes': recipes})

def view_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    return render(request, 'recipes/recipe_detail.html', {'recipe': recipe})

def create_recipe(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES) # Handle image uploads
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.user = request.user # Associate with current user
            recipe.save()
            return redirect('recipe_detail', recipe_id=recipe.pk) # Redirect to detail view
    else:
        form = RecipeForm()
    return render(request, 'recipes/recipe_create.html', {'form': form})

def update_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    if request.user != recipe.user: # Check for authorization
        return HttpResponseRedirect('/') # Or a proper access denied view
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', recipe_id=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'recipes/recipe_update.html', {'form': form, 'recipe': recipe})

def delete_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    if request.user != recipe.user: # Authorization check
        return HttpResponseRedirect('/') # Access denied
    if request.method == 'POST':
        recipe.delete()
        return redirect('recipe_list')
    return render(request, 'recipes/recipe_delete.html', {'recipe': recipe})
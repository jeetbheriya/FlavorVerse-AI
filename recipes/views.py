from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q 
from .models import MainIngredient, Cuisine, PrepTime, Type, Recipe, AIGeneratedRecipe
from rest_framework import generics
from .models import Recipe
from .serializers import RecipeSerializer
import google.generativeai as genai
import json

# Initialize Gemini API
API_KEY = "AIzaSyCTSyuImJ2J_alyHPbQMyfSsLnOaWvIFvU"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

def recipes(request):
    # check if user is authenticated
    if not request.user.is_authenticated:
        # user is not logged in
        return redirect('log-in') # redirect to login page
        
    main_ingredients = MainIngredient.objects.all()
    recipe_types = Type.objects.all()
    prep_times = PrepTime.objects.all()
    cuisines = Cuisine.objects.all()

    context = {
        'main_ingredients': main_ingredients,
        'recipe_types': recipe_types,
        'prep_times': prep_times,
        'cuisines': cuisines
    }
    if request.method == 'POST':
        form = request.POST
        # create recipe
        try:
            recipe = Recipe (
            recipe_author= request.user, 
            recipe_name = form['recipe_name'],
            recipe_method = form['recipe_method'],
            recipe_ingredients = form['recipe_ingredients'],
            recipe_cuisine = Cuisine.objects.get(cuisine_name = form['cuisine']),
            recipe_main_ingredient = MainIngredient.objects.get(ingredient_name = form['main_ingredient']),
            recipe_type = Type.objects.get(type_name = form['recipe_type']),
            recipe_prep_time = PrepTime.objects.get(prep_time = form['prep_time']),
            )

            # include optional fields if they exist
            if form['recipe_description'] != '':
                recipe.recipe_description = form['recipe_description']
            if request.FILES.get('recipe_image'):
                recipe.recipe_image = request.FILES['recipe_image']
            recipe.save()

            return redirect('/')
        # handle errors
        except Exception as e:
            messages.warning(request, e)

    return render(request, 'recipes/create_recipe.html', context)

def advanced_search(request):
    main_ingredients = MainIngredient.objects.all()
    recipe_types = Type.objects.all()
    prep_times = PrepTime.objects.all()
    cuisines = Cuisine.objects.all()

    if request.method == 'POST':
        form = request.POST
        recipes = Recipe.objects.filter(
            Q(recipe_name__icontains=form['recipe_name']) &
            Q(recipe_description__icontains=form['recipe_description']) &
            Q(recipe_main_ingredient__ingredient_name__icontains=form['main_ingredient']) &
            Q(recipe_cuisine__cuisine_name__icontains=form['cuisine']) &
            Q(recipe_type__type_name__icontains=form['recipe_type']) & 
            Q(recipe_prep_time__prep_time__icontains=form['prep_time'])   
        ) 
        context = {
            'recipes': recipes,
            'msg': 'Found ' + str(len(recipes)) + ' results for your search query' 
        }
        return render(request, 'base/home.html', context)   
        
    context = {
        'main_ingredients': main_ingredients,
        'recipe_types': recipe_types,
        'prep_times': prep_times,
        'cuisines': cuisines
    }
    return render(request, 'recipes/search.html', context)

def handle_recipe_pages(request, id):
    recipe = Recipe.objects.get(id=id)
    
    context = {
        'recipe': recipe,
        
    }
    return render(request, 'recipes/recipe.html', context)

def get_main_ingredients(request):
    main_ingredients = MainIngredient.objects.all()
    context = { 
        'objects': main_ingredients,
        'obj_type': 'main-ingredients'
    }
    return render(request, 'obj.html', context)

def get_recipe_types(request):
    recipe_types = Type.objects.all()
    context = { 
        'objects': recipe_types,
        'obj_type': 'recipe_types'
    }
    return render(request, 'obj.html', context)

def get_cuisines(request):
    cuisines = Cuisine.objects.all()
    context = { 
        'objects': cuisines,
        'obj_type': 'cuisines'
    }
    return render(request, 'obj.html', context)

def handle_main_ingredients(request, id):
    recipes = Recipe.objects.filter(recipe_main_ingredient=id)
    context = {
        'recipes': recipes,
    } 
    return render(request, 'base/home.html', context)

def handle_recipe_types(request, id):
    recipes = Recipe.objects.filter(recipe_type=id)
    context = {
        'recipes': recipes,
    } 
    return render(request, 'base/home.html', context)

def handle_cuisines(request, id):
    recipes = Recipe.objects.filter(recipe_cuisine=id)
    context = {
        'recipes': recipes,
    } 
    return render(request, 'base/home.html', context)

def update_recipe(request, id):
    recipe = Recipe.objects.get(id=id)
    
    # Check if user is recipe author or superuser
    if request.user != recipe.recipe_author and not request.user.is_superuser:
        context = {'error': 'You are not authorized to edit this recipe'}
        return render(request, 'error.html', context)
        
    main_ingredients = MainIngredient.objects.all()
    recipe_types = Type.objects.all()
    prep_times = PrepTime.objects.all()
    cuisines = Cuisine.objects.all()

    context = {
        'main_ingredients': main_ingredients,
        'recipe_types': recipe_types,
        'prep_times': prep_times,
        'cuisines': cuisines,
        'recipe': recipe
    }

    if request.method == 'POST':
        try:
            form = request.POST
            recipe.recipe_name = form['recipe_name']
            recipe.recipe_method = form['recipe_method']
            recipe.recipe_ingredients = form['recipe_ingredients']
            recipe.recipe_main_ingredient =  MainIngredient.objects.get(ingredient_name = form['main_ingredient'])
            recipe.recipe_cuisine = Cuisine.objects.get(cuisine_name = form['cuisine'])
            recipe.recipe_type = Type.objects.get(type_name = form['recipe_type'])
            recipe.recipe_prep_time = PrepTime.objects.get(prep_time = form['prep_time'])

            # include optional fields if they exist
            if form['recipe_description'] != '':
                recipe.recipe_description = form['recipe_description']
            if request.FILES.get('recipe_image'):
                recipe.recipe_image = request.FILES['recipe_image']
            # save the recipe     
            recipe.save()

            return redirect('home')
        # handle errors
        except Exception as e:
            messages.warning(request, e)

    return render(request, 'recipes/update_recipe.html', context)

def delete_recipe(request, id):
    recipe = Recipe.objects.get(id = id)
    # Check if user is recipe author or superuser
    if request.user == recipe.recipe_author or request.user.is_superuser:
        if request.method == 'GET':
            context = { 'obj': recipe.recipe_name }
            return render(request, 'delete.html', context)

        if request.method == 'POST':
            # Delete associated AI generated recipe if it exists
            AIGeneratedRecipe.objects.filter(generated_recipe=recipe).delete()
            recipe.delete()
            return redirect('/')
    else:
        context = {'error': 'You are not authorized to delete this recipe'}
        return render(request, 'error.html', context)

def generate_ai_recipe(request):
    if not request.user.is_authenticated:
        return redirect('log-in')
    
    cuisines = Cuisine.objects.all()
    
    if request.method == 'POST':
        try:
            dietary_restrictions = request.POST.getlist('dietary_restrictions')
            preferred_cuisines = request.POST.getlist('preferred_cuisines')
            available_ingredients = request.POST.getlist('available_ingredients')
            
            if not any([dietary_restrictions, preferred_cuisines, available_ingredients]):
                messages.warning(request, "Please provide at least one preference (dietary restrictions, cuisines, or ingredients).")
                return redirect('generate-recipe')
            
            # Prepare prompt for Gemini
            prompt = f"""Create a recipe based on these preferences:
            
            Dietary Restrictions: {', '.join(dietary_restrictions) if dietary_restrictions else 'None'}
            Preferred Cuisines: {', '.join(preferred_cuisines) if preferred_cuisines else 'Any'}
            Available Ingredients: {', '.join(available_ingredients) if available_ingredients else 'Any common ingredients'}
            
            Respond with ONLY a JSON object in this EXACT format:
            {{
                "recipe_name": "Name of the recipe",
                "recipe_description": "A brief description of the dish",
                "recipe_ingredients": [
                    "ingredient 1 with quantity",
                    "ingredient 2 with quantity",
                    ...
                ],
                "recipe_method": [
                    "Step 1: Detailed instruction",
                    "Step 2: Detailed instruction",
                    ...
                ],
                "cuisine": "{preferred_cuisines[0] if preferred_cuisines else 'International'}",
                "prep_time": "quick",
                "main_ingredient": "{available_ingredients[0] if available_ingredients else 'versatile'}"
            }}
            
        """

            # Generate recipe using Gemini
            response = model.generate_content(prompt)
            
            try:
                # Clean the response text and parse JSON
                response_text = response.text.strip()
                if response_text.startswith('```json'):
                    response_text = response_text[7:-3]
                elif response_text.startswith('```'):
                    response_text = response_text[3:-3]
                
                recipe_data = json.loads(response_text)
                
                # Validate required fields
                required_fields = ['recipe_name', 'recipe_description', 'recipe_ingredients', 
                                 'recipe_method', 'cuisine', 'prep_time', 'main_ingredient']
                for field in required_fields:
                    if field not in recipe_data:
                        raise ValueError(f"Missing required field: {field}")

                # Format ingredients as a bulleted list
                if isinstance(recipe_data['recipe_ingredients'], list):
                    recipe_data['recipe_ingredients'] = "• " + "\n• ".join(recipe_data['recipe_ingredients'])
                
                # Format method steps as a bulleted list like ingredients
                if isinstance(recipe_data['recipe_method'], list):
                    recipe_data['recipe_method'] = "• " + "\n• ".join(recipe_data['recipe_method'])
                
                # Create Recipe object
                recipe = Recipe(
                    recipe_author=request.user,
                    recipe_name=recipe_data['recipe_name'],
                    recipe_description=recipe_data['recipe_description'],
                    recipe_method=recipe_data['recipe_method'],
                    recipe_ingredients=recipe_data['recipe_ingredients'],
                    recipe_image='https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQjymCegPp2jahalOEvVFAd58jIW9CP69UW5A&s'  # Default AI recipe image
                )
                
                # Handle cuisine
                try:
                    recipe.recipe_cuisine = Cuisine.objects.get(cuisine_name=recipe_data['cuisine'])
                except Cuisine.DoesNotExist:
                    recipe.recipe_cuisine = Cuisine.objects.create(cuisine_name=recipe_data['cuisine'])
                
                # Handle main ingredient
                recipe.recipe_main_ingredient = MainIngredient.objects.get_or_create(
                    ingredient_name=recipe_data['main_ingredient']
                )[0]
                
                # Handle prep time
                recipe.recipe_prep_time = PrepTime.objects.get_or_create(
                    prep_time=recipe_data['prep_time']
                )[0]
                
                # Set a default type
                recipe.recipe_type = Type.objects.first()
                
                recipe.save()
                
                # Save AI generation details
                ai_recipe = AIGeneratedRecipe(
                    user=request.user,
                    dietary_restrictions=', '.join(dietary_restrictions),
                    preferred_cuisines=', '.join(preferred_cuisines),
                    available_ingredients=', '.join(available_ingredients),
                    generated_recipe=recipe
                )
                ai_recipe.save()
                
                messages.success(request, "Recipe generated successfully!")
                return redirect('recipe-page', id=recipe.id)
                
            except json.JSONDecodeError as e:
                messages.warning(request, "Failed to generate a valid recipe. Please try again.")
                print(f"JSON Parse Error: {str(e)}")
                print(f"Response text: {response.text}")
                
            except ValueError as e:
                messages.warning(request, f"Error in recipe generation: {str(e)}")
                
            except Exception as e:
                messages.warning(request, "An unexpected error occurred. Please try again.")
                print(f"Unexpected error: {str(e)}")
            
        except Exception as e:
            messages.warning(request, f"Error processing your request: {str(e)}")
    
    context = {
        'cuisines': cuisines,
    }
    return render(request, 'recipes/generate_recipe.html', context)

def my_generated_recipes(request):
    if not request.user.is_authenticated:
        return redirect('log-in')
    
    generated_recipes = AIGeneratedRecipe.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'generated_recipes': generated_recipes
    }
    return render(request, 'recipes/my_generated_recipes.html', context)

def home(request):
    """
    This view fetches all recipes and displays them on the homepage.
    """
    recipes = Recipe.objects.all() 
    context = {'recipes': recipes}
    return render(request, 'recipes_list.html', context)

def recipe_page(request, recipe_id):
    """
    This view fetches a single recipe and displays its details.
    """
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    context = {'recipe': recipe}
    return render(request, 'recipe_detail.html', context)

class RecipeListCreate(generics.ListCreateAPIView):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer

class RecipeDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
from django.urls import path, include
from .views import RecipeListCreate, RecipeDetail
from . import views

urlpatterns = [
    path('', views.recipes, name='recipes'),
    path('main-ingredients/', views.get_main_ingredients, name='main-ingredients'),
    path('recipe-types/', views.get_recipe_types, name='recipe-types'),
    path('cuisines/', views.get_cuisines, name='cuisines'),
    path('advanced-search/', views.advanced_search, name='advanced-search'),
    path('generate-recipe/', views.generate_ai_recipe, name='generate-recipe'),
    path('my-generated-recipes/', views.my_generated_recipes, name='my-generated-recipes'),
    path('api/recipes/', RecipeListCreate.as_view(), name='recipe-list-create'),
    path('', views.home, name='/'),
    
    # UUID paths
    path('main-ingredients/<str:id>/', views.handle_main_ingredients, name='main-ingredients-id'),
    path('recipe-types/<str:id>/', views.handle_recipe_types, name='recipe-types-id'),
    path('cuisines/<str:id>/', views.handle_cuisines, name='cuisines-id'),
    path('update-recipe/<str:id>/', views.update_recipe, name='update-recipe'),
    path('delete-recipe/<str:id>/', views.delete_recipe, name='delete-recipe'),
    path('<str:id>/', views.handle_recipe_pages, name='recipe-page'),
    path('api/recipes/<int:pk>/', RecipeDetail.as_view(), name='recipe-detail'),
    path('recipe/<int:recipe_id>/', views.recipe_page, name='recipe-page'),
]




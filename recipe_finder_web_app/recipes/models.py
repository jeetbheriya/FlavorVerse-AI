from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User  # For user authentication

# Recipe Model
class Recipe(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) # Links recipe to the user who created it
    name = models.CharField(max_length=200)
    ingredients = models.TextField()
    method = models.TextField()
    type = models.CharField(max_length=100) # e.g., 'Dessert', 'Main Course'
    preparation_time = models.IntegerField(help_text="Preparation time in minutes")
    cuisine = models.CharField(max_length=100) # e.g., 'Italian', 'Mexican'
    main_ingredient = models.CharField(max_length=100)
    image = models.ImageField(upload_to='recipe_images/', blank=True, null=True) # Optional image upload
    description = models.TextField(blank=True) # Optional description

    def __str__(self):
        return self.name

# Example of adding extra fields to the User model (optional, but can be useful):
# Profile Model
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    # Add other profile-related fields as needed (e.g., location, website)

    def __str__(self):
        return self.user.username
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from recipes.models import Recipe
# Create your views here.


def home_page(request):
    q = request.GET.get('q')
    if q is not None:
        recipes = Recipe.objects.filter(recipe_name__icontains=q)
        return redirect('/')
    else:
        recipes = Recipe.objects.all()
    context = { 'recipes':recipes } # add contenxt later
    return render(request, 'base/home.html', context)

def sign_up(request):
    if request.method == 'POST':
        crd = request.POST

        # Validate that first and last names do not contain numbers
        first_name = crd.get('first_name')
        last_name = crd.get('last_name')

        if not first_name or not first_name.isalpha():
            messages.warning(request, 'First name must contain only letters.')
            return render(request, 'base/signup.html')
        
        if not last_name or not last_name.isalpha():
            messages.warning(request, 'Last name must contain only letters.')
            return render(request, 'base/signup.html')

        # Check if passwords match
        if crd['password'] != crd['password2']:
            messages.warning(request, 'Passwords do not match')
            return render(request, 'base/signup.html')

        # Try to sign the user up
        try:
            user = User.objects.create_user(crd['username'], None, crd['password'])
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('log-in')
        except Exception as e:
            messages.warning(request, e)
            return render(request, 'base/signup.html')

    return render(request, 'base/signup.html')

def log_in(request):
    if request.method == 'POST':
        username = request.POST["username"]
        password = request.POST["password"]

        
        user = authenticate(request, username=username, password=password)
        if user is not None:
        # A backend authenticated the credentials
            login(request, user)
            return redirect('/')
        else:
            # No backend authenticated the credentials
            messages.warning(request, 'Username or password is wrong')
        

    return render(request, 'base/login.html')

def log_out(request):
    # log out user if user is logged in
    if request.user.is_authenticated:
        logout(request)
    
    return redirect('home')

def user_profile(request, id):
    user = User.objects.get(id=id)
    recipes = Recipe.objects.filter(recipe_author=user)
    context = { 
        'recipes': recipes,
        'msg': 'Recipes posted by ' + user.username + ":"
    }
    return render(request, 'base/home.html', context)
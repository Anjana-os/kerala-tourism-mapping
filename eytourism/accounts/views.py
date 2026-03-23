from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from . import views
from tourism.models import Favorite

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # check passwords match
        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        # create user
        user = User.objects.create_user(
            username=username,
            password=password1
        )

        login(request, user)   # auto login after signup
        return redirect('categories')

    return render(request, 'signup.html')
from django.contrib.auth import logout
from django.views.decorators.http import require_POST

@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
def my_favorites(request):
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'my-favorites.html', {'favorites': favorites})
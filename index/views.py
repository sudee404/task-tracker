from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages

from index.forms import CustomUserCreationForm

def home(request):
    return render(request, 'index/home.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome aboard.')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'index/register.html', {'form': form})
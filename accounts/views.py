from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model, login, logout, authenticate
from store.models import *
from accounts.models import *

User = get_user_model()

# Create your views here.

def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        user = authenticate(username=username, password=password)
        if user:
            request.session['user'] = username
            login(request, user)
            return redirect('liste')
    else:
        return render(request, 'accounts/login.html')

def liste(request):
    user = request.session['user']
    print(user)
    name = "Santa Lucia Mvan"
    customers = Customer.objects.filter(supermarche=name)
    print(customers)
    return render(request, 'accounts/liste.html', context={"customers": customers})
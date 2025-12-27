from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def login_view(request):
    if request.user.is_authenticated:
        return redirect_user(request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect_user(user)
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'accounts/login.html')


def redirect_user(user):
    """
    Redirect user based on role/app access
    """
    if user.is_superuser:
        return redirect('/admin/')  # or a master dashboard later

    if user.app_access == 'akgt':
        return redirect('/akgt/')

    if user.app_access == 'akwgt':
        return redirect('/akwgt/')

    # fallback safety
    return redirect('accounts:login')


def logout_view(request):
    logout(request)
    return redirect('accounts:login')

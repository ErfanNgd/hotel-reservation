
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST

from .forms import RegisterForm


def register_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accounts:dashboard')

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


def login_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('accounts:dashboard')

    else:
        form = AuthenticationForm()

    form.fields['username'].label = 'Email'

    return render(request, 'accounts/login.html', {
        'form': form
    })


@login_required
def dashboard_view(request):

    return render(request, 'accounts/dashboard.html')


@require_POST
def logout_view(request):

    logout(request)

    return redirect('accounts:login')

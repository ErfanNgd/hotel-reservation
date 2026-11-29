
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):

    class Meta:
        model = User
        fields = [
            'full_name',
            'email',
            'phone',
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        # کاربران ثبت‌نام‌شده از سایت همیشه مشتری هستند
        user.role = User.Role.CUSTOMER

        if commit:
            user.save()

        return user

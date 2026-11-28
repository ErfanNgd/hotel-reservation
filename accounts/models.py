from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from unicodedata import normalize
from django.core.validators import MinValueValidator, MaxValueValidator



class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    USERNAME_FIELD = 'email'

    class Role(models.TextChoices):
        MANAGER = "Manager"
        CUSTOMER = "Customer"

    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15 , unique=True)
    role = models.CharField(max_length=10 , choices=Role.choices , default=Role.CUSTOMER)
    created_at = models.DateTimeField(auto_now_add=True)

    REQUIRED_FIELDS = ['full_name' , 'phone']
    objects = UserManager()




class UserPreference(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='preference'
    )

    preferred_city = models.CharField(
        max_length=100,
        blank=True
    )

    min_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    max_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    def __str__(self):
        return f'Preferences of {self.user.email}'


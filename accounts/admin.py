from django.contrib import admin
from .models import User , UserPreference
from django.contrib.auth.admin import UserAdmin

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'full_name', 'phone', 'role' , 'is_active')
    search_fields = ('email', 'phone')

    readonly_fields = ('created_at',)

    fieldsets = (
        ('Account Info', {
            'fields': ('email', 'password')
        }),
        ('Personal Info', {
            'fields': ('full_name', 'phone')

        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions', 'role')
        }),
        ('System Info', {
            'fields': ( 'last_login', 'date_joined')
        }),
    )

    add_fieldsets = (
        ('Signup Info', {'fields': ('email', 'full_name', 'phone' ,'role' , 'password1', 'password2')}),
    )

    ordering = ('email',)

admin.site.register(User, CustomUserAdmin)
admin.site.register(UserPreference)

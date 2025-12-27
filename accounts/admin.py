from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    model = User

    list_display = ('username', 'email', 'is_superuser', 'app_access')
    list_filter = ('app_access', 'is_superuser')

    fieldsets = DjangoUserAdmin.fieldsets + (
        ('App Access Control', {'fields': ('app_access',)}),
    )

    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ('App Access Control', {'fields': ('app_access',)}),
    )

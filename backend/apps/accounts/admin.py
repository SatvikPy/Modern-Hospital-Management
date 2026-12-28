from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "email", "username", "first_name", "last_name", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "username", "first_name", "last_name", "phone")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "last_login", "date_joined")

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Hospital Role & Contact", {"fields": ("role", "phone", "created_at")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Hospital Role & Contact", {"fields": ("email", "role", "phone", "first_name", "last_name")}),
    )

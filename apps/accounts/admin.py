from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Profile, User


@admin.register(User)
class AccountAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations du compte", {"fields": ("email", "first_name", "last_name", "role")}),
    )
    fieldsets = UserAdmin.fieldsets + (("TchadExam", {"fields": ("role",)}),)
    list_display = ("username", "email", "first_name", "last_name", "role", "is_active")
    list_filter = ("role", "is_active", "is_staff")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "created_at")
    search_fields = ("user__username", "user__email")

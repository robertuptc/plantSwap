from django.contrib import admin
from .models import Profile

# Register your models here.
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["username", "user", "status", "zip_code", "created_at"]
    list_filter = ["status"]
    search_fields = ["username", "user__email"]
    readonly_fields = ["id", "created_at", "updated_at"]
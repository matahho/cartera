from django.contrib.admin import ModelAdmin, register

from accounts.models import User


@register(User)
class UserAdmin(ModelAdmin):
    fields = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_superuser', 'date_joined']
    list_display = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone_number')
    actions = ['reset_user_throttle_cache', 'reset_anon_throttle']
    ordering = ['-date_joined']

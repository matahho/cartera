from django.contrib.admin import ModelAdmin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class UserPMAdmin(PMAdminDefaultPermissionsMixin, ModelAdmin):
    fields = ['enigma_id', 'name', 'username']
    list_display = ('enigma_id', 'name')
    search_fields = ['enigma_id', 'name']

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            return ['enigma_id', 'username']
        return ['username']

    def save_model(self, request, obj, form, change):
        if not change:
            obj.username = obj.enigma_id
        return super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return True

    def has_change_permission(self, request, obj=...):
        return True


superuser_admin_site.register(User, UserAdmin)
pm_admin_site.register(User, UserPMAdmin)

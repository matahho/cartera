from django.contrib.admin import ModelAdmin

from accounts.models import User
from core.admin import superuser_admin_site


class UserAdmin(ModelAdmin):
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


superuser_admin_site.register(User, UserAdmin)

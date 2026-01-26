from django.contrib.admin import ModelAdmin, register

from accounts.models import User


@register(User)
class UserAdmin(ModelAdmin):
    fields = ['enigma_id']
    list_display = ('enigma_id',)
    readonly_fields = ('enigma_id',)
    search_fields = ['enigma_id']

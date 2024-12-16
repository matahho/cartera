from django.db import transaction

from actions.models import ActorChoice
from core.admin import market_admin_site
from securities.models import Security, SecurityChange
from django.contrib import admin
from securities.models.underwrite_details import UnderwriteDetails


admin.site.register(Security)

admin.site.register(SecurityChange)


class SecurityMarketAdmin(admin.ModelAdmin):
    search_fields = ['symbol', 'name']

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


market_admin_site.register(Security, SecurityMarketAdmin)


@admin.register(UnderwriteDetails)
class UnderwriteDetailsAdmin(admin.ModelAdmin):
    list_display = ('security', 'underlying_asset', 'conversion_date', 'modified')
    fields = ('security', 'underlying_asset', 'conversion_date')

    def save_model(self, request, obj, form, change):
        from actions.underwrites.utils import (
            create_underwrite_conversion_for_respective_portfolios,
        )

        if not change:
            with transaction.atomic():
                obj.save()
                create_underwrite_conversion_for_respective_portfolios(
                    underwrite_detail=obj,
                    tracing_number=obj.uuid,
                    actor=ActorChoice.ADMIN_ACTIVITY,
                )

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register

from portfolios.models import (
    Portfolio,
)


@register(Portfolio)
class PortfolioAdmin(ModelAdmin):
    list_display = ['name', 'portfolio_manager']
    ordering = ['-created']
    search_fields = ['name', 'portfolio_manager']

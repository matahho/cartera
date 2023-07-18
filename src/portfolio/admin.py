from django.contrib import admin

from portfolio.models import (
    Portfolio,
    PortfolioItem,
)

admin.site.register(Portfolio)
admin.site.register(PortfolioItem)

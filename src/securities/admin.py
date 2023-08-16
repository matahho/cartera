from django.contrib import admin

from securities.models import (
    Security,
    MarketDataHistory
)

admin.site.register(Security)
admin.site.register(MarketDataHistory)

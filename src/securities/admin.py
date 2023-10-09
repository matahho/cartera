from django.contrib import admin

from securities.models import (
    Security, SecurityChange
)

admin.site.register(Security)

admin.site.register(SecurityChange)

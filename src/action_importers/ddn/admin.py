from django.contrib import admin

from action_importers.ddn.models import DDNImportRequest


@admin.register(DDNImportRequest)
class DDNImportRequestAdmin(admin.ModelAdmin):
    pass

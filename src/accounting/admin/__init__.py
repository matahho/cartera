from django.contrib import admin

from accounting.admin.chart_of_accounts import ChartOfAccountsModelAdmin
from accounting.admin.entity import EntityModelAdmin
from accounting.admin.ledger import LedgerModelAdmin
from accounting.models import EntityModel, ChartOfAccountModel, LedgerModel

admin.site.register(EntityModel, EntityModelAdmin)
admin.site.register(ChartOfAccountModel, ChartOfAccountsModelAdmin)
admin.site.register(LedgerModel, LedgerModelAdmin)

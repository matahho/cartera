from django.db import models
from django.utils.translation import gettext_lazy as _


class CommissionAmountAbstractModel(models.Model):
    brokers_commission_amount = models.BigIntegerField(
        _('Brokers Commission Amount'), default=0
    )

    bourse_retail_trades_commission_amount = models.BigIntegerField(
        _('Bourse Retail Trades Commission Amount'), default=0
    )

    central_depository_commission_amount = models.BigIntegerField(
        _('Central Depository Commission Amount'), default=0
    )

    IT_management_commission_amount = models.BigIntegerField(
        _('IT Management Commission Amount'), default=0
    )

    bourse_supervision_commission_amount = models.BigIntegerField(
        _('Bourse Supervision Commission Amount'), default=0
    )

    rayan_commission_amount = models.BigIntegerField(
        _('Rayan Commission Amount'), default=0
    )

    tax_commission_amount = models.BigIntegerField(
        _('Tax Commission Amount'), default=0
    )

    class Meta:
        abstract = True

    def retrieve_commission_amount_breakdown_from_db(self):
        from commissions.models.trade_commission import COMMISSION_FIELDS

        rate_breakdown = {}

        for item in COMMISSION_FIELDS:
            rate = getattr(self, f'{item}_commission_amount')
            rate_breakdown[f'{item}_commission_amount'] = rate

        rate_breakdown['tax_commission_amount'] = getattr(self, 'tax_commission_amount')

        return rate_breakdown

from django.db import models
from django.utils.translation import gettext_lazy as _


class CommissionRateAbstractModel(models.Model):
    brokers_rate = models.DecimalField(
        _('Brokers Commission Rate'), max_digits=12, decimal_places=10, default=0
    )

    bourse_retail_trades_rate = models.DecimalField(
        'Bourse Retail Trades Commission Rate',
        max_digits=12,
        decimal_places=10,
        default=0,
    )

    central_depository_rate = models.DecimalField(
        _('Central Depository Commission Rate'),
        max_digits=12,
        decimal_places=10,
        default=0,
    )

    IT_management_rate = models.DecimalField(
        _('IT Management Commission Rate'), max_digits=12, decimal_places=10, default=0
    )

    bourse_supervision_rate = models.DecimalField(
        _('Bourse Supervision Commission Rate'),
        max_digits=12,
        decimal_places=10,
        default=0,
    )

    rayan_rate = models.DecimalField(
        _('Rayan Commission Rate'), max_digits=12, decimal_places=10, default=0
    )

    tax_rate = models.DecimalField(
        _('Tax Commission Rate'), max_digits=12, decimal_places=10, default=0
    )

    class Meta:
        abstract = True

    def retrieve_commission_rate_breakdown_from_db(self):
        from commissions.models.trade_commission import COMMISSION_FIELDS

        rate_breakdown = {}

        for item in COMMISSION_FIELDS:
            rate = getattr(self, f'{item}_rate')
            rate_breakdown[f'{item}_rate'] = rate

        rate_breakdown['tax_rate'] = getattr(self, 'tax_rate')

        return rate_breakdown

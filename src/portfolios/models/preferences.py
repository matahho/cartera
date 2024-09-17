from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from portfolios.exceptions import ModelNotEditableError
from securities.models import Security


class ReturnRateFormulaChoices(models.TextChoices):
    MWRR = ('mwrr', 'MWRR')
    TWRR = ('twrr', 'TWRR')


class PortfolioPreferencesLog(TimeStampedModel):
    DEFAULT_ANNUAL_INTEREST_RATE = 0.25
    portfolio = models.ForeignKey(
        'portfolios.Portfolio', on_delete=models.CASCADE, verbose_name=_('Portfolio')
    )
    stock_sale_commission_rate = models.FloatField(
        _('Stock Sale Commission Rate'),
        default=Security.STOCK_SALE_DEFAULT_COMMISSION_RATE,
    )
    interest_rate = models.FloatField(
        _('Interest Rate'), default=DEFAULT_ANNUAL_INTEREST_RATE
    )
    return_rate_formula = models.CharField(
        _('Return Rate Formula'),
        max_length=10,
        choices=ReturnRateFormulaChoices.choices,
        default=ReturnRateFormulaChoices.MWRR,
    )

    def save(self, *args, **kwargs):
        if self.pk:
            raise ModelNotEditableError
        super(PortfolioPreferencesLog, self).save(*args, **kwargs)
        from portfolios.preferences_utils import get_portfolio_preferences

        get_portfolio_preferences.cache_clear()

    class Meta:
        ordering = ['-created']

    @classmethod
    def get_default_in_memory(cls):
        return cls(portfolio_id=-1)

from functools import cache

from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from brokers.default_broker import get_default_broker
from brokers.models import Broker
from portfolios.exceptions import ModelNotEditableError
from xtra.ttl_cache import ttl_cache


def _get_default_broker_pk():
    return get_default_broker().pk


class ReturnRateFormulaChoices(models.TextChoices):
    MWRR = ('mwrr', 'MWRR')
    TWRR = ('twrr', 'TWRR')


class PortfolioPreferencesLog(TimeStampedModel):
    DEFAULT_ANNUAL_INTEREST_RATE = 0.25
    portfolio = models.ForeignKey(
        'portfolios.Portfolio', on_delete=models.CASCADE, verbose_name=_('Portfolio')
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

    default_broker = models.ForeignKey(
        to=Broker,
        on_delete=models.PROTECT,
        verbose_name=_('Default Portfolio Broker'),
        default=_get_default_broker_pk,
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
    @cache
    def get_default_in_memory(cls):
        return cls(portfolio_id=-1, default_broker=get_default_broker())

    @classmethod
    @ttl_cache(ttl_in_seconds=600)
    def get_list_for_a_portfolio(cls, portfolio):
        return list(
            PortfolioPreferencesLog.objects.filter(portfolio=portfolio).order_by(
                '-created'
            )
        )

from functools import cache

from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel, UUIDModel

from core.utils.time import (
    get_timezone_adjusted_max_datetime_of_a_date,
)
from portfolios.preferences_utils import get_portfolio_preferences


class ReceivableTypeChoice(models.TextChoices):
    dps = ('dps', _('DPS'))
    dismissed_stock_right = ('dismissed_stock_right', _('Dismissed Stock Right'))
    receivable_transfer = ('receivable_transfer', _('Receivable Transfer'))


class Receivable(TimeStampedModel, UUIDModel):
    type = models.CharField(
        _('Type'), max_length=30, choices=ReceivableTypeChoice.choices
    )
    causal_action = models.ForeignKey(
        to='actions.BaseAction',
        on_delete=models.CASCADE,
        verbose_name=_('Causal Action'),
        related_name='+',
    )
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        on_delete=models.CASCADE,
        verbose_name=_('Portfolio'),
        related_name='receivables',
    )
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='receivables',
    )
    datetime = models.DateTimeField(
        _('Datetime'),
    )
    forecasted_payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )

    class Meta:
        ordering = [
            'datetime',
        ]

        indexes = [BTreeIndex(fields=['datetime'])]

    def get_checkout_action(self):
        return getattr(self, 'checkout_and_deposit', None) or getattr(
            self, 'checkout_and_withdrawal', None
        )

    @property
    def checkout_datetime(self):
        checkout_action = self.get_checkout_action()
        if checkout_action:
            return checkout_action.datetime
        return None

    def get_is_checked_out_at_a_datetime(self, datetime):
        checkout_action = self.get_checkout_action()
        return checkout_action and datetime >= self.checkout_datetime

    def get_discounted_value(self, date, portfolio_preferences=None):
        datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        if self.get_is_checked_out_at_a_datetime(datetime):
            return 0
        if self.forecasted_payday is None or date >= self.forecasted_payday:
            return self.get_amount()
        remaining_days = (self.forecasted_payday - date).days
        preferences = portfolio_preferences or get_portfolio_preferences(
            portfolio=self.portfolio_id, date=date
        )
        interest_rate = preferences.interest_rate
        return self.get_amount() / ((1 + interest_rate) ** (remaining_days / 365))

    @cache
    def get_amount(self):
        return self.causal_action.get_subclass_related_instance().get_total_amount()

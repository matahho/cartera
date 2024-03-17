from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel, UUIDModel

from actions.models import BaseAction
from portfolios.preferences_utils import get_portfolio_preferences


class ReceivableTypeChoice(models.TextChoices):
    dps = ('dps', _('DPS'))
    dismissed_stock_right = ('dismissed_stock_right', _('Dismissed Stock Right'))


class ReceivableChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='receivable_changes',
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='receivable_changes',
        editable=False,
    )
    total_value_change = models.FloatField(
        _('Total Value'),
    )
    datetime = models.DateTimeField(
        _('Time of Change'),
    )
    payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )

    class Meta:
        ordering = [
            'datetime',
        ]

    def get_adjusted_total_value_change(self, date):
        if self.payday is None or date > self.payday:
            return self.total_value_change
        remaining_days = (self.payday - date).days
        interest_rate = get_portfolio_preferences(
            portfolio=self.portfolio, date=date
        ).interest_rate
        return self.total_value_change / ((1 + interest_rate) ** (remaining_days / 365))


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
    checkout_action = models.ForeignKey(
        to='actions.BaseAction',
        on_delete=models.SET_NULL,
        verbose_name=_('Checkout Action'),
        related_name='+',
        default=None,
        null=True,
        blank=True,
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
    amount = models.FloatField(
        _('Amount'),
    )

    class Meta:
        ordering = [
            'datetime',
        ]

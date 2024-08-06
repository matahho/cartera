from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel, UUIDModel

from portfolios.preferences_utils import get_portfolio_preferences


class ReceivableTypeChoice(models.TextChoices):
    dps = ('dps', _('DPS'))
    dismissed_stock_right = ('dismissed_stock_right', _('Dismissed Stock Right'))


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
    forecasted_payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )

    class Meta:
        ordering = [
            'datetime',
        ]

    def get_discounted_value(self, date):
        if self.checkout_action and date >= self.checkout_action.datetime.date():
            return 0
        if self.forecasted_payday is None or date >= self.forecasted_payday:
            return self.amount
        remaining_days = (self.forecasted_payday - date).days
        interest_rate = get_portfolio_preferences(
            portfolio=self.portfolio, date=date
        ).interest_rate
        return self.amount / ((1 + interest_rate) ** (remaining_days / 365))

    @property
    def checkout_datetime(self):
        if self.checkout_action:
            return self.checkout_action.datetime
        return None

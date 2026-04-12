from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.utils.translation import gettext_lazy as _
from actions.mixins import ActionModelWithMeetingSideEffectMixin
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from brokers.models import Broker
from commissions.models.commission_amount_model_mixin import (
    CommissionAmountAbstractModel,
)
from commissions.models.commission_rate_model_mixin import CommissionRateAbstractModel
from securities.models import Security, SecurityChange
from securities.models.security import SecurityTypeChoices


class Buy(
    BaseAction,
    CommissionRateAbstractModel,
    CommissionAmountAbstractModel,
    ActionModelWithMeetingSideEffectMixin,
):
    volume = models.PositiveBigIntegerField(verbose_name=_('Volume'))
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    inoperative_price = models.PositiveBigIntegerField(
        verbose_name=_('Inoperative Price Per Share')
    )
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='buys',
    )
    security_type = models.CharField(
        _('Security Type'),
        choices=SecurityTypeChoices.choices,
        max_length=30,
        null=True,
        db_index=True,
    )
    broker = models.ForeignKey(
        to=Broker,
        on_delete=models.PROTECT,
        verbose_name=_('Broker'),
    )
    re_portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='+',
        null=True,
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=-self.total_value,
            datetime=self.datetime,
            action=self,
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            security=self.security,
            volume_change=self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.BUY

    def get_affected_security(self):
        return self.security

    def save(self, *args, **kwargs):
        self.broker = self.portfolio.default_broker
        self.security_type = self.security.security_type
        self.re_portfolio = self.portfolio
        super().save(*args, **kwargs)

    class Meta:
        indexes = (BTreeIndex(fields=['re_portfolio', 'security_type']),)

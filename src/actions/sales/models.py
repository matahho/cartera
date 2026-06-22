from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.utils import timezone
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from actions.mixins import (
    ActionModelWithMeetingSideEffectMixin,
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
    CashbackMixin,
)
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange

from commissions.models.commission_amount_model_mixin import (
    CommissionAmountAbstractModel,
)
from commissions.models.commission_rate_model_mixin import CommissionRateAbstractModel
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import Security, SecurityChange


class Sale(
    CashbackMixin,
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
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
        related_name='sales',
    )
    broker = models.ForeignKey(
        to='brokers.Broker',
        on_delete=models.PROTECT,
        verbose_name=_('Broker'),
    )

    csd_transaction_id = models.CharField(
        verbose_name=_('CSD Transaction ID'),
        max_length=50,
        null=True,
        blank=True,
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.total_value,
            datetime=self.datetime,
            action=self,
        )

        SecurityChange.objects.create(
            portfolio=self.portfolio,
            security=self.security,
            volume_change=-self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.SALE

    def get_affected_security(self):
        return self.security

    def save(self, *args, **kwargs):
        if self.broker_id is None:
            self.broker = get_portfolio_preferences(
                portfolio=self.portfolio.id, date=timezone.now().date()
            ).default_broker
        super().save(*args, **kwargs)

    class Meta:
        indexes = (
            BTreeIndex(fields=['re_portfolio', 'security_type']),
            BTreeIndex(fields=['re_portfolio', 'security']),
            BTreeIndex(fields=['re_portfolio', 'csd_transaction_id']),
        )

        constraints = [
            models.UniqueConstraint(
                fields=['re_portfolio', 'csd_transaction_id'],
                name='unique_portfolio_csd_transaction_id_for_sales',
                condition=Q(csd_transaction_id__isnull=False),
            )
        ]

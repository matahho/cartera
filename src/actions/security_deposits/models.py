import logging

from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from actions.mixins import (
    BaseCashFlowAction,
    ActionModelWithMeetingSideEffectMixin,
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
)
from actions.models import BaseAction, ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
)
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import SecurityChange
from securities.price_v2 import Price
from securities.repository import SecurityRepository
from units.models import UnitsChange

logger = logging.getLogger('django')


class SecurityDeposit(
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
    BaseAction,
    BaseCashFlowAction,
    ActionModelWithMeetingSideEffectMixin,
):
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )
    total_paid_amount = models.BigIntegerField(_('Total Paid Amount'))
    deposit_volume = models.BigIntegerField(_('Deposit Volume'))
    deposit_price = models.PositiveIntegerField(_('Deposit Price'))
    is_tradable = models.BooleanField(_('Is Tradable'), default=True)
    issuance_nav_per_unit = models.PositiveIntegerField(
        verbose_name=_('Issuance NAV per unit')
    )
    net_cash_flow = models.BigIntegerField(
        verbose_name=_('Net Cash Flow'),
    )
    broker = models.ForeignKey(
        to='brokers.Broker',
        on_delete=models.PROTECT,
        verbose_name=_('Broker'),
        null=True,
        blank=True,
    )

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.security,
            volume_change=self.deposit_volume,
            datetime=self.datetime,
            action=self,
            portfolio=self.portfolio,
            is_tradable=self.is_tradable,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
            volume_change=self._get_unit_change_volume(),
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.SECURITY_DEPOSIT

    def _get_unit_change_volume(self):
        return self._get_total_value() / self.issuance_nav_per_unit

    def _get_total_value(self):
        return self.deposit_volume * self.deposit_price

    def get_net_cash_flow(self):
        return self.net_cash_flow

    def _calculate_net_cash_flow_from_inputs(self):
        price = Price()
        gross_value = int(
            self.deposit_volume
            * (
                price.get_price_of_security_for_a_date(
                    self.security.enigma_id, self.datetime.date()
                )
                or self.deposit_price
            )
        )

        security_with_trade_market = SecurityRepository().get_by_id(self.security_id)

        commission_amount_with_sign = (
            CommissionCalculatorWithCache().calculate_commission_amount_with_sign(
                security_with_trade_market,
                action_type=ActionTypeChoice.SALE,
                date=self.datetime.date(),
                trade_value=gross_value,
            )
        )

        return gross_value + commission_amount_with_sign

    def get_affected_security(self):
        return self.security

    def full_clean(self, *args, **kwargs):
        if self.net_cash_flow is None:
            self.net_cash_flow = self._calculate_net_cash_flow_from_inputs()
        return super().full_clean(*args, **kwargs)

    def save(self, *args, **kwargs):
        if self.broker_id is None:
            self.broker = get_portfolio_preferences(
                portfolio=self.portfolio.id, date=timezone.now().date()
            ).default_broker
        super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(issuance_nav_per_unit__gt=0),
                name='issuance_nav_greater_than_zero_constraint',
            )
        ]
        indexes = (
            BTreeIndex(fields=['re_portfolio', 'security_type']),
            BTreeIndex(fields=['re_portfolio', 'security']),
        )

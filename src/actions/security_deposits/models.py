import logging

from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from actions.mixins import BaseCashFlowAction, ActionModelWithMeetingSideEffectMixin
from actions.models import BaseAction, ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from securities.exceptions import CommissionDoesNotExists
from securities.models import SecurityChange, SecurityWithTradeMarket
from securities.price_v2 import Price
from units.models import UnitsChange

logger = logging.getLogger('django')


class SecurityDeposit(
    BaseAction, BaseCashFlowAction, ActionModelWithMeetingSideEffectMixin
):
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )
    total_paid_amount = models.PositiveBigIntegerField(_('Total Paid Amount'))
    deposit_volume = models.PositiveIntegerField(_('Deposit Volume'))
    deposit_price = models.PositiveIntegerField(_('Deposit Price'))
    is_tradable = models.BooleanField(_('Is Tradable'), default=True)
    issuance_nav_per_unit = models.PositiveIntegerField(
        verbose_name=_('Issuance NAV per unit')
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
        price = Price()
        gross_value = self.deposit_volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.datetime.date()
            )
            or self.deposit_price
        )
        if not isinstance(self.security, SecurityWithTradeMarket):
            security_with_trade_market = (
                SecurityWithTradeMarket.objects.prefetch_related(
                    'underwrite_detail', 'fund_detail'
                ).get(id=self.security.id)
            )
        else:
            security_with_trade_market = self.security
        try:
            commission_amount_with_sign = (
                CommissionCalculatorWithCache().get_commission_amount_with_sign(
                    security_with_trade_market,
                    action_type=ActionTypeChoice.SALE,
                    date=self.datetime.date(),
                    trade_value=gross_value,
                )
            )
        except CommissionDoesNotExists as e:
            logger.error(e, exc_info=True, extra={'combination': e.combination})
            commission_rate = DEFAULT_COMMISSIONS.get(
                security_with_trade_market.security_type, DEFAULT_COMMISSIONS['default']
            )
            return gross_value * (1 - commission_rate.get(ActionTypeChoice.SALE, 0))

        return gross_value + commission_amount_with_sign

    def get_affected_security(self):
        return self.security

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(issuance_nav_per_unit__gt=0),
                name='issuance_nav_greater_than_zero_constraint',
            )
        ]

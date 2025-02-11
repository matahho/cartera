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


class SecurityWithdrawal(
    BaseAction, BaseCashFlowAction, ActionModelWithMeetingSideEffectMixin
):
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )
    withdrawal_volume = models.PositiveIntegerField(_('Withdrawal Volume'))
    withdrawal_price = models.PositiveIntegerField(_('Withdrawal Price'))
    redemption_nav_per_unit = models.FloatField(
        verbose_name=_('Redemption NAV per unit')
    )

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.security,
            volume_change=self.withdrawal_volume * -1,
            datetime=self.datetime,
            action=self,
            portfolio=self.portfolio,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
            volume_change=self._get_unit_change_volume() * -1,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.SECURITY_WITHDRAWAL

    def _get_unit_change_volume(self):
        return self._get_total_value() / self.redemption_nav_per_unit

    def _get_total_value(self):
        return self.withdrawal_price * self.withdrawal_volume

    def get_net_cash_flow(self):
        price = Price()
        gross_value = self.withdrawal_volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.datetime.date()
            )
            or self.withdrawal_price
        )
        security_with_trade_market = SecurityWithTradeMarket.objects.get(
            id=self.security.id
        )
        try:
            commission_amount_with_sign = (
                CommissionCalculatorWithCache().get_commission_amount_with_sign(
                    security_with_trade_market,
                    action_type=ActionTypeChoice.SALE,
                    date=self.datetime.date(),
                    trade_value=gross_value,
                    today_trade_value_before_this_trade=0,
                )
            )
        except CommissionDoesNotExists as e:
            logger.error(e, exc_info=True, extra={'combination': e.combination})
            commission_rate = DEFAULT_COMMISSIONS.get(
                security_with_trade_market.security_type, DEFAULT_COMMISSIONS['default']
            )
            return (
                gross_value * (1 - commission_rate.get(ActionTypeChoice.SALE, 0)) * -1
            )
        return (gross_value + commission_amount_with_sign) * -1

    def get_affected_security(self):
        return self.security

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(redemption_nav_per_unit__gt=0),
                name='redemption_nav_greater_than_zero_constraint',
            )
        ]

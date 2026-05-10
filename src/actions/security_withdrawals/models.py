import logging

from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.db.models import Q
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
from securities.models import SecurityChange
from securities.price_v2 import Price
from securities.repository import SecurityRepository
from units.models import UnitsChange

logger = logging.getLogger('django')


class SecurityWithdrawal(
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
    BaseAction,
    BaseCashFlowAction,
    ActionModelWithMeetingSideEffectMixin,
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
        security_with_trade_market = SecurityRepository().get_by_id(self.security_id)

        commission_amount_with_sign = (
            CommissionCalculatorWithCache().calculate_commission_amount_with_sign(
                security_with_trade_market,
                action_type=ActionTypeChoice.SALE,
                date=self.datetime.date(),
                trade_value=gross_value,
            )
        )
        return (gross_value + commission_amount_with_sign) * -1

    def get_affected_security(self):
        return self.security

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(redemption_nav_per_unit__gt=0),
                name='redemption_nav_greater_than_zero_constraint',
            )
        ]
        indexes = (
            BTreeIndex(fields=['re_portfolio', 'security_type']),
            BTreeIndex(fields=['re_portfolio', 'security']),
        )

from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from receivables.models import ReceivableChange
from units.models import UnitsChange


class CheckoutAndDeposit(BaseAction):
    amount = models.FloatField(_('Amount'))
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )

    def visit_security_performance(
        self, security_performance, volume, cost, sold_volume, sold_value
    ):
        return security_performance, volume, cost, sold_volume, sold_value

    def _set_type(self):
        self.action_type = ActionTypeChoice.checkout_and_deposit

    def _apply_changes(self):
        ReceivableChange.objects.create(
            total_value_change=self.amount * -1,
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
        )
        BalanceChange.objects.create(
            change_amount=self.amount,
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
        )


class CheckoutAndWithdraw(BaseAction):
    amount = models.FloatField(_('Amount'))
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )
    redemption_nav_per_unit = models.FloatField(_('redemption_nav_per_unit'))

    def visit_security_performance(
        self, security_performance, volume, cost, sold_volume, sold_value
    ):
        return security_performance, volume, cost, sold_volume, sold_value

    def _set_type(self):
        self.action_type = ActionTypeChoice.checkout_and_withdraw

    def _apply_changes(self):
        ReceivableChange.objects.create(
            total_value_change=self.amount * -1,
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
        )

        UnitsChange.objects.create(
            volume_change=self.get_number_of_units_to_redeem() * -1,
            datetime=self.datetime,
            portfolio=self.portfolio,
            action=self,
        )

    def get_number_of_units_to_redeem(self):
        return self.amount / self.redemption_nav_per_unit

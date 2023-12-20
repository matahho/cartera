from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from units.models import UnitsChange


class Withdrawal(BaseAction):
    redemption_nav_per_unit = models.FloatField(
        verbose_name=_('Redemption NAV per unit')
    )
    redeemed_units = models.FloatField()

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.redemption_nav_per_unit * -self.redeemed_units,
            datetime=self.datetime,
            action=self,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            volume_change=-self.redeemed_units,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.WITHDRAWAL

    def get_total_value(self):
        return self.redemption_nav_per_unit * self.redeemed_units * -1

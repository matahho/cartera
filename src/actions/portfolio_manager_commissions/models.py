from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange


class PortfolioManagerCommission(BaseAction):
    amount = models.FloatField(_('Amount'))

    def _set_type(self):
        self.action_type = ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION

    def _apply_changes(self):
        BalanceChange.objects.create(
            action=self,
            change_amount=self.amount * -1,
            datetime=self.datetime,
            portfolio=self.portfolio,
        )

    def visit_security_performance(
        self, security_performance, volume, cost, sold_volume, sold_value
    ):
        return volume, cost, sold_volume, sold_value

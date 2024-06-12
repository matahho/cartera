from django.db import models
from django.utils.translation import gettext_lazy as _
from securities.models import Security
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange


class InvestmentYield(BaseAction):
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='+',
    )

    def _apply_changes(self):
        # TODO : FUND & BOND VALIDATION
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.total_value,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.INVESTMENT_YIELD

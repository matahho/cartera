from django.db import models
from actions.models import BaseAction, ActionTypeChoice
from django.utils.translation import gettext_lazy as _
from balance.models import BalanceChange
from securities.models import Security


class CostAmendment(BaseAction):
    change_amount = models.BigIntegerField(verbose_name=_('Change Amount'))
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='cost_amendments',
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=-self.change_amount,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.COST_AMENDMENT

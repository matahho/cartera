from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from receivables.models import ReceivableChange, Receivable, ReceivableTypeChoice
from securities.models import SecurityChange


class StockRightDismissal(BaseAction):
    stock_right_security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='+',
    )
    dismissed_volume = models.PositiveIntegerField(_('Dismissed Volume'))
    receivable_amount_per_share = models.FloatField(_('Receivable Amount per Share'))

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.stock_right_security,
            volume_change=self.dismissed_volume * -1,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )
        ReceivableChange.objects.create(
            total_value_change=self.dismissed_volume * self.receivable_amount_per_share,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )
        Receivable.objects.create(
            portfolio=self.portfolio,
            causal_action=self,
            datetime=self.datetime,
            amount=self.dismissed_volume * self.receivable_amount_per_share,
            security=self.stock_right_security,
            type=ReceivableTypeChoice.dismissed_stock_right,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.STOCK_RIGHT_DISMISSAL

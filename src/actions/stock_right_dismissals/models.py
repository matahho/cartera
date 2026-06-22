from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.mixins import ReceivableCausalActionMixin
from actions.models import BaseAction, ActionTypeChoice
from receivables.models import Receivable, ReceivableTypeChoice
from securities.models import SecurityChange


class StockRightDismissal(BaseAction, ReceivableCausalActionMixin):
    stock_right_security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='+',
    )
    dismissed_volume = models.PositiveBigIntegerField(_('Dismissed Volume'))
    total_receivable_amount = models.PositiveBigIntegerField(
        _('Total Receivable Amount')
    )

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.stock_right_security,
            volume_change=self.dismissed_volume * -1,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )
        Receivable.objects.create(
            portfolio=self.portfolio,
            causal_action=self,
            datetime=self.datetime,
            security=self.stock_right_security,
            type=ReceivableTypeChoice.dismissed_stock_right,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.STOCK_RIGHT_DISMISSAL

    def get_total_amount(self):
        return self.total_receivable_amount

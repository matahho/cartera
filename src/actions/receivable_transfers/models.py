from django.db import models
from django.utils.translation import gettext_lazy as _
from actions.models import BaseAction, ActionTypeChoice
from receivables.models import Receivable, ReceivableTypeChoice
from actions.mixins import ReceivableCausalActionMixin, BaseCashFlowAction


class ReceivableTransfer(BaseAction, ReceivableCausalActionMixin, BaseCashFlowAction):
    security = models.ForeignKey('securities.Security', on_delete=models.PROTECT)
    payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )
    total_receivable_volume = models.PositiveBigIntegerField(
        _('Total Receivable Volume')
    )
    total_receivable_amount = models.PositiveBigIntegerField(
        _('Total Receivable Amount')
    )

    def get_total_amount(self):
        return self.total_receivable_amount

    def _apply_changes(self):
        Receivable.objects.create(
            type=ReceivableTypeChoice.receivable_transfer,
            portfolio=self.portfolio,
            causal_action=self,
            security=self.security,
            datetime=self.datetime,
            forecasted_payday=self.payday,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.RECEIVABLE_TRANSFER

    def get_net_cash_flow(self):
        return self.total_receivable_amount

    class Meta:
        verbose_name_plural = 'Receivable Transfers'

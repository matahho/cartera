from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from receivables.models import ReceivableChange, Receivable, ReceivableTypeChoice


class DPS(BaseAction):
    DPS_DEFAULT_PAYDAY_IN_DAYS = 8 * 30
    dividend_per_share = models.FloatField(_('Dividend Per Share'))
    share_count = models.FloatField(_('Share Count'))
    security = models.ForeignKey('securities.Security', on_delete=models.PROTECT)
    payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )

    def get_total_amount(self):
        return self.dividend_per_share * self.share_count

    def _set_type(self):
        self.action_type = ActionTypeChoice.DPS

    def _apply_changes(self):
        ReceivableChange.objects.create(
            total_value_change=self.get_total_amount(),
            action=self,
            datetime=self.datetime,
            portfolio=self.portfolio,
            payday=self.payday,
        )
        Receivable.objects.create(
            type=ReceivableTypeChoice.dps,
            portfolio=self.portfolio,
            causal_action=self,
            security=self.security,
            datetime=self.datetime,
            amount=self.get_total_amount(),
        )

    class Meta:
        verbose_name_plural = 'DPS'

    def __str__(self):
        return f'DPS of security {self.security} for portfolio {self.portfolio}'

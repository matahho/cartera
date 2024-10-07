from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.mixins import ReceivableCausalActionMixin
from actions.models import BaseAction, ActionTypeChoice
from receivables.models import Receivable, ReceivableTypeChoice
from securities.models import SecurityAggregation


class DPS(BaseAction, ReceivableCausalActionMixin):
    DPS_DEFAULT_PAYDAY_IN_DAYS = 8 * 30
    dividend_per_share = models.FloatField(_('Dividend Per Share'))
    security = models.ForeignKey('securities.Security', on_delete=models.PROTECT)
    payday = models.DateField(
        _('Payday'),
        null=True,
        blank=True,
    )

    def get_total_amount(self):
        return self.dividend_per_share * self.get_dynamic_share_count()

    def _set_type(self):
        self.action_type = ActionTypeChoice.DPS

    def _apply_changes(self):
        Receivable.objects.create(
            type=ReceivableTypeChoice.dps,
            portfolio=self.portfolio,
            causal_action=self,
            security=self.security,
            datetime=self.datetime,
            forecasted_payday=self.payday,
        )

    class Meta:
        verbose_name_plural = 'DPS'

    def __str__(self):
        return f'DPS of security {self.security} for portfolio {self.portfolio}'

    def get_dynamic_share_count(self):
        return SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
            self.security,
            {'datetime__lte': self.datetime, 'portfolio_id': self.portfolio_id},
        )

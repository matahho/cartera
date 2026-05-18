from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.mixins import ActionModelWithMeetingSideEffectMixin
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import SecurityChange, Security


class StockRightUsage(BaseAction, ActionModelWithMeetingSideEffectMixin):
    stock_right_security = models.ForeignKey(
        'securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Stock Right Security'),
        related_name='+',
    )
    original_security = models.ForeignKey(
        'securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Stock Right Security'),
        related_name='+',
    )
    used_volume = models.PositiveBigIntegerField(_('Used Volume'))

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.stock_right_security,
            volume_change=self.used_volume * -1,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )
        SecurityChange.objects.create(
            security=self.original_security,
            volume_change=self.used_volume,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
            is_tradable=False,
        )
        BalanceChange.objects.create(
            change_amount=self.get_balance_change_amount(),
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.STOCK_RIGHT_USAGE

    def get_balance_change_amount(self):
        return self.used_volume * Security.SECURITY_NOMINAL_PRICE * -1

    def get_affected_security(self):
        return self.original_security

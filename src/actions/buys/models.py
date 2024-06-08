from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import Security, SecurityChange
from securities import utils as security_utils
from securities.models import OptionValueChange


class Buy(BaseAction):
    volume = models.PositiveBigIntegerField(verbose_name=_('Volume'))
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    inoperative_price = models.PositiveBigIntegerField(
        verbose_name=_('Inoperative Price Per Share')
    )
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='buys',
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=-self.total_value,
            datetime=self.datetime,
            action=self,
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            security=self.security,
            volume_change=self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )
        if security_utils.is_option(self.security):
            OptionValueChange.objects.create(
                portfolio=self.portfolio,
                value_change=self.total_value,
                datetime=self.datetime,
                action=self,
            )

    def _set_type(self):
        self.action_type = ActionTypeChoice.BUY

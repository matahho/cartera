from django.db import models
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import Security, SecurityChange
from django.utils.translation import gettext_lazy as _


class Underwrite(BaseAction):
    security = models.ForeignKey(
        Security,
        verbose_name='Underwrite Security',
        on_delete=models.PROTECT,
        related_name='+',
    )

    underlying_asset = models.ForeignKey(
        Security,
        verbose_name='Original Security',
        on_delete=models.PROTECT,
        related_name='+',
    )
    volume = models.PositiveBigIntegerField(verbose_name=_('Volume'))
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    inoperative_price = models.PositiveBigIntegerField(
        verbose_name=_('Inoperative Price Per Share')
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
            security=self.underlying_asset,
            volume_change=self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.UNDERWRITE

from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import Security, SecurityChange


class Sale(BaseAction):
    volume = models.PositiveBigIntegerField(verbose_name=_('Volume'))
    price = models.PositiveBigIntegerField(verbose_name=_('Price'))
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='sales',
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.price * self.volume,
            datetime=self.datetime,
            action=self,
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            security=self.security,
            volume_change=-self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.SALE

    def visit_security_performance(
        self, security_performance, volume, cost, sold_volume, sold_value
    ):
        return security_performance.calculate_change_by_sale(
            self, volume, cost, sold_volume, sold_value
        )

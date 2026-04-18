from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from actions.mixins import BaseCashFlowAction
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from brokers.models import Broker
from portfolios.preferences_utils import get_portfolio_preferences
from units.models import UnitsChange


class Withdrawal(BaseAction, BaseCashFlowAction):
    redemption_nav_per_unit = models.FloatField(
        verbose_name=_('Redemption NAV per unit')
    )
    redeemed_units = models.FloatField()
    broker = models.ForeignKey(
        to=Broker,
        on_delete=models.PROTECT,
        verbose_name=_('Broker'),
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.redemption_nav_per_unit * -self.redeemed_units,
            datetime=self.datetime,
            action=self,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            volume_change=-self.redeemed_units,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.WITHDRAWAL

    def get_total_value(self):
        return self.redemption_nav_per_unit * self.redeemed_units * -1

    def get_net_cash_flow(self):
        return self.get_total_value()

    def save(self, *args, **kwargs):
        if self.broker_id is None:
            self.broker = get_portfolio_preferences(
                portfolio=self.portfolio.id, date=timezone.now().date()
            ).default_broker
        super().save(*args, **kwargs)

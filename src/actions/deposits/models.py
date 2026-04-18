from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from actions.mixins import BaseCashFlowAction
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from brokers.models import Broker
from portfolios.preferences_utils import get_portfolio_preferences
from units.models import UnitsChange


class Deposit(BaseAction, BaseCashFlowAction):
    issuance_nav_per_unit = models.FloatField(verbose_name=_('Issuance NAV per unit'))
    issued_units = models.FloatField()
    broker = models.ForeignKey(
        to=Broker,
        on_delete=models.PROTECT,
        verbose_name=_('Broker'),
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.issuance_nav_per_unit * self.issued_units,
            datetime=self.datetime,
            action=self,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            volume_change=self.issued_units,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.DEPOSIT

    def get_net_cash_flow(self):
        return self.issuance_nav_per_unit * self.issued_units

    def save(self, *args, **kwargs):
        if self.broker_id is None:
            self.broker = get_portfolio_preferences(
                portfolio=self.portfolio.id, date=timezone.now().date()
            ).default_broker
        super().save(*args, **kwargs)

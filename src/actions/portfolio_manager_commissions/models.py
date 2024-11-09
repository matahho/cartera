from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange


class PortfolioManagerCommission(BaseAction):
    amount = models.FloatField(_('Amount'))
    portfolio_manager_description = models.TextField(
        verbose_name=_('Portfolio Manager Description'),
        blank=True,
        null=True,
        help_text=_('Portfolio Manager Description about other costs'),
    )

    def _set_type(self):
        self.action_type = ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION

    def _apply_changes(self):
        BalanceChange.objects.create(
            action=self,
            change_amount=self.amount * -1,
            datetime=self.datetime,
            portfolio=self.portfolio,
        )

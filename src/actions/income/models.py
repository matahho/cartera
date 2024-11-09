from django.core import validators
from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange


class Income(BaseAction):
    amount = models.PositiveBigIntegerField(
        _('Amount'), validators=[validators.MinValueValidator(0)]
    )
    portfolio_manager_description = models.TextField(
        verbose_name=_('Income Description'),
        blank=True,
        null=True,
        help_text=_('Income Description'),
    )

    def _set_type(self):
        self.action_type = ActionTypeChoice.INCOME

    def _apply_changes(self):
        BalanceChange.objects.create(
            action=self,
            change_amount=self.amount,
            datetime=self.datetime,
            portfolio=self.portfolio,
        )

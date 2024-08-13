from rest_framework.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from securities.models import Security
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models.security import SecurityTypeChoices


class InvestmentYield(BaseAction):
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='+',
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=self.total_value,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.INVESTMENT_YIELD

    def clean(self):
        if self.security.security_type not in [
            SecurityTypeChoices.FUND,
            SecurityTypeChoices.BOND,
            SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
        ]:
            raise ValidationError(
                'Security should be Fund or Bond for Investment yield'
            )

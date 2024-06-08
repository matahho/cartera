from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from securities import utils as security_utils
from securities.models import SecurityChange, OptionValueChange
from units.models import UnitsChange


class SecurityWithdrawal(BaseAction):
    security = models.ForeignKey(
        'securities.Security', on_delete=models.PROTECT, verbose_name=_('Security')
    )
    withdrawal_volume = models.PositiveIntegerField(_('Withdrawal Volume'))
    withdrawal_price = models.PositiveIntegerField(_('Withdrawal Price'))
    redemption_nav_per_unit = models.FloatField(
        verbose_name=_('Redemption NAV per unit')
    )

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.security,
            volume_change=self.withdrawal_volume * -1,
            datetime=self.datetime,
            action=self,
            portfolio=self.portfolio,
        )
        UnitsChange.objects.create(
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
            volume_change=self._get_unit_change_volume() * -1,
        )
        if security_utils.is_option(self.security):
            OptionValueChange.objects.create(
                portfolio=self.portfolio,
                action=self,
                datetime=self.datetime,
                value_change=self._get_total_value() * -1,
            )

    def _set_type(self):
        self.action_type = ActionTypeChoice.SECURITY_WITHDRAWAL

    def _get_unit_change_volume(self):
        return self._get_total_value() / self.redemption_nav_per_unit

    def _get_total_value(self):
        return self.withdrawal_price * self.withdrawal_volume

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=Q(redemption_nav_per_unit__gt=0),
                name='redemption_nav_greater_than_zero_constraint',
            )
        ]

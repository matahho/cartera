from django.db import models
from django.db.models import Q, CheckConstraint
from django.utils.translation import gettext_lazy as _

from actions.mixins import BaseCashFlowAction
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from receivables.api.exceptions import AlreadyCheckedOutError
from receivables.models import Receivable
from units.models import UnitsChange


class CheckoutAndDeposit(BaseAction):
    receivable = models.OneToOneField(
        'receivables.Receivable',
        on_delete=models.CASCADE,
        related_name='checkout_and_deposit',
        verbose_name=_('Receivable'),
        null=False,
        blank=False,
    )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CHECKOUT_AND_DEPOSIT

    def _apply_changes(self):
        BalanceChange.objects.create(
            change_amount=self.get_amount(),
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
        )

    def get_security(self):
        return self.receivable.security

    def get_amount(self):
        return self.receivable.get_amount()

    def clean(self):
        if CheckoutAndWithdrawal.objects.filter(
            receivable_id=self.receivable.id
        ).exists():
            raise AlreadyCheckedOutError

    @classmethod
    def _get_model_with_security_reference(cls):
        return Receivable

    @classmethod
    def _get_security_lookup_str(cls, security_field):
        return f'receivable__{security_field}'


class CheckoutAndWithdrawal(BaseAction, BaseCashFlowAction):
    redemption_nav_per_unit = models.FloatField(_('redemption_nav_per_unit'))
    receivable = models.OneToOneField(
        'receivables.Receivable',
        related_name='checkout_and_withdrawal',
        on_delete=models.CASCADE,
        verbose_name=_('Receivable'),
        null=False,
        blank=False,
    )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL

    def _apply_changes(self):
        UnitsChange.objects.create(
            volume_change=self.get_number_of_units_to_redeem() * -1,
            datetime=self.datetime,
            portfolio=self.portfolio,
            action=self,
        )

    def get_number_of_units_to_redeem(self):
        return (
            self.get_amount() / self.redemption_nav_per_unit
            if self.redemption_nav_per_unit
            else 0
        )

    def get_security(self):
        return self.receivable.security

    def get_amount(self):
        return self.receivable.get_amount()

    def clean(self):
        if CheckoutAndDeposit.objects.filter(receivable_id=self.receivable).exists():
            raise AlreadyCheckedOutError

    def get_net_cash_flow(self):
        return self.get_amount() * -1

    @classmethod
    def _get_model_with_security_reference(cls):
        return Receivable

    @classmethod
    def _get_security_lookup_str(cls, security_field):
        return f'receivable__{security_field}'

    class Meta:
        constraints = [
            CheckConstraint(
                condition=Q(redemption_nav_per_unit__gt=0),
                name='redemption_nav_per_unit must be greater than zero',
            )
        ]

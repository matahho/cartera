from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.db.models import F, Q
from django.db.models.lookups import Exact
from django.utils.translation import gettext_lazy as _

from actions.mixins import (
    ActionModelWithMeetingSideEffectMixin,
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
)
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import SecurityChange
from securities.models.option_details import OptionTypeChoices


class OptionSettlement(
    PortfolioAndSecurityTypeDeNormalizationActionMixin,
    BaseAction,
    ActionModelWithMeetingSideEffectMixin,
):
    """
    In this model all volumes can be negative. A negative volume indicates settlement of a short position:
    In case of:
        Long-Call settlement: underlying asset increases, strike cost subtracted from balance, cash settlement
        amount added to balance (if ITM), option volume decreases

        Short-Call settlement: underlying asset decreases, strike cost added to balance, cash settlement
        amount subtracted from balance (if ITM), option volume increases

        Long-Put settlement: underlying asset decreases, strike cost added to balance, cash settlement
        amount added to balance (if ITM), option volume decreases

        Short-Put settlement: underlying asset increases, strike cost subtracted from balance, cash settlement
        amount added to balance (if ITM), option volume increases

    """

    option_type = models.CharField(
        _('Option Type'), max_length=4, choices=OptionTypeChoices.choices
    )
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        related_name='+',
        verbose_name=_('Security'),
    )
    underlying_asset = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        related_name='+',
        verbose_name=_('Underlying Asset'),
    )
    strike_price = models.IntegerField(_('Strike Price'))
    contract_size = models.IntegerField(_('Contract Size'))
    underlying_asset_price = models.IntegerField(_('Underlying Asset Price'))
    dismissed_volume = models.IntegerField(_('Dismissed Volume'))
    cash_settlement_volume = models.IntegerField(_('Cash Settlement Volume'))
    physical_settlement_volume = models.IntegerField(_('Physical Settlement Volume'))
    defaulted_volume = models.BigIntegerField(_('Defaulted Volume'), default=0)
    settlement_commission_amount = models.BigIntegerField(
        _('Settlement Commission Amount'), default=0
    )
    settlement_commission_rate = models.DecimalField(
        _('Settlement Commission Rate'), max_digits=12, decimal_places=10, default=0
    )
    defaulted_penalty_amount = models.BigIntegerField(
        _('Defaulted Option Penalty Amount'), default=0
    )
    defaulted_penalty_rate = models.DecimalField(
        _('Defaulted Option Penalty Rate'),
        max_digits=12,
        decimal_places=10,
        default=0,
    )

    csd_transaction_id = models.CharField(
        verbose_name=_('CSD Transaction ID'),
        max_length=50,
        null=True,
        blank=True,
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
            change_amount=self.get_total_balance_change(),
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
            security=self.underlying_asset,
            volume_change=self.get_underlying_asset_change(),
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
            security=self.security,
            volume_change=self.get_option_volume_change(),
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.OPTION_SETTLEMENT

    def get_affected_security(self):
        return self.underlying_asset

    def get_physical_settlement_value(self):
        return (
            self.strike_price
            * self.physical_settlement_volume
            * self.contract_size
            * (1 if self.option_type == OptionTypeChoices.CALL else -1)
        )

    def get_cash_settlement_value(self):
        return self.get_moneyness() * self.cash_settlement_volume * self.contract_size

    def get_moneyness(self):
        return (self.underlying_asset_price - self.strike_price) * (
            1 if self.option_type == OptionTypeChoices.CALL else -1
        )

    def get_defaulted_balance_change(self):
        """
        Fine received by buyer (positive for long, negative for short) when the seller defaults.

        If buyer exercises OTM, the seller only pays the 1% penalty — no moneyness differential.
        (Related-Link:
            https://optionbaaz.ir/article/26/%D9%86%DA%A9%D9%88%D9%84-
            %D9%82%D8%B1%D8%A7%D8%B1%D8%AF%D8%A7%D8%AF-
            %D8%A7%D8%AE%D8%AA%DB%8C%D8%A7%D8%B1-
            %D9%85%D8%B9%D8%A7%D9%85%D9%84%D9%87
        )

        Formula: (max(0, moneyness) × defaulted_volume × contract_size) +
                    (1% × strike_price × defaulted_volume × contract_size)
        """
        moneyness_part = (
            max(0, self.get_moneyness()) * self.defaulted_volume * self.contract_size
        )
        penalty_part = (
            self.strike_price * self.defaulted_volume * self.contract_size // 100
        )
        return moneyness_part + penalty_part

    def _get_total_commission_amount(self):
        return self.settlement_commission_amount + self.defaulted_penalty_amount

    def get_total_balance_change(self):
        regular_settlement = self.get_cash_settlement_value() - (
            self.get_physical_settlement_value()
        )
        return (
            regular_settlement
            + self.get_defaulted_balance_change()
            + self._get_total_commission_amount()
        )

    def get_underlying_asset_change(self):
        return (self.physical_settlement_volume * self.contract_size) * (
            1 if self.option_type == OptionTypeChoices.CALL else -1
        )

    def get_option_volume_change(self):
        return -(
            self.physical_settlement_volume
            + self.cash_settlement_volume
            + self.dismissed_volume
            + self.defaulted_volume
        )

    class Meta:
        indexes = (
            BTreeIndex(fields=['re_portfolio', 'security_type']),
            BTreeIndex(fields=['re_portfolio', 'security']),
            BTreeIndex(fields=['re_portfolio', 'csd_transaction_id']),
        )

        constraints = [
            models.UniqueConstraint(
                fields=['re_portfolio', 'csd_transaction_id'],
                name='unique_portfolio_csd_transaction_id_for_option_settlements',
                condition=Q(csd_transaction_id__isnull=False),
            ),
            models.CheckConstraint(
                name='option_settlement_volumes_must_have_same_sign',
                check=(
                    Q(dismissed_volume__gte=0)
                    & Q(cash_settlement_volume__gte=0)
                    & Q(physical_settlement_volume__gte=0)
                    & Q(defaulted_volume__gte=0)
                )
                | (
                    Q(dismissed_volume__lte=0)
                    & Q(cash_settlement_volume__lte=0)
                    & Q(physical_settlement_volume__lte=0)
                    & Q(defaulted_volume__lte=0)
                ),
            ),
            models.CheckConstraint(
                name='option_settlement_total_volume_must_not_be_zero',
                check=~Exact(
                    F('dismissed_volume')
                    + F('cash_settlement_volume')
                    + F('physical_settlement_volume')
                    + F('defaulted_volume'),
                    0,
                ),
            ),
        ]

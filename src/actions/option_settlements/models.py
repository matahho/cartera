from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from actions.mixins import PortfolioAndSecurityTypeDeNormalizationActionMixin
from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from securities.models import SecurityChange
from securities.models.option_details import OptionTypeChoices


class OptionSettlement(PortfolioAndSecurityTypeDeNormalizationActionMixin, BaseAction):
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

    def get_physical_strike_cost(self):
        return self.strike_price * self.physical_settlement_volume * self.contract_size

    def get_cash_settlement_value(self):
        return self.get_moneyness() * self.cash_settlement_volume * self.contract_size

    def get_moneyness(self):
        return self.underlying_asset_price - self.strike_price

    def get_total_balance_change(self):
        return (self.get_cash_settlement_value() - self.get_physical_strike_cost()) * (
            1 if self.option_type == OptionTypeChoices.CALL else -1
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
            )
        ]

import logging

from django.utils.functional import cached_property

from actions.deposits.models import Deposit
from actions.models import ActionTypeChoice
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from brokers.default_broker import get_default_broker
from portfolios.calculation_contexts.portfolio_calculation_context import (
    CalculationContext,
)
from portfolios.nav_calculator.concrete_calculators import (
    PortfolioNAVCalculator,
    PortfolioManagerNAVCalculator,
)
from securities.models.security import OPTION_TYPES, SecurityTypeChoices
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from units.models import UnitsChange

logger = logging.getLogger('django')


class FilteredCalculationContext(CalculationContext):
    def __init__(
        self,
        target_datetime,
        excluded_securities,
        portfolio=None,
        portfolio_manager=None,
    ):
        super().__init__(target_datetime, portfolio, portfolio_manager)
        assert (
            self._portfolio is not None
        ), 'Filtered CalculationContext requires a portfolio object and does not work on portfolio manager'
        self._excluded_securities = excluded_securities
        self._excluded_securities_id_set = set(
            [sec.id for sec in self._excluded_securities]
        )

    @cached_property
    def _excluded_actions(self):
        stocks = []
        stock_rights = []
        options = []
        for sec in self._excluded_securities:
            if sec.security_type in OPTION_TYPES:
                options.append(sec)
                continue
            if sec.security_type == SecurityTypeChoices.STOCK_RIGHT:
                stock_rights.append(sec)
                continue
            stocks.append(sec)
        stock_actions = (
            StockQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=stocks,
                target_datetime=self.target_datetime,
                aggregate_trades=False,
            )
            if stocks
            else []
        )

        stock_right_actions = (
            StockRightQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=stock_rights,
                target_datetime=self.target_datetime,
                aggregate_trades=False,
            )
            if stock_rights
            else []
        )
        option_actions = (
            OptionQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=options,
                target_datetime=self.target_datetime,
                aggregate_trades=False,
            )
            if options
            else []
        )
        return stock_actions + stock_right_actions + option_actions

    @cached_property
    def _excluded_actions_id_set(self):
        return set([action.id for action in self._excluded_actions])

    @cached_property
    def _replacing_cashflows(self):
        buys = []
        sales = []
        for item in self._excluded_actions:
            if item.action_type == ActionTypeChoice.BUY:
                buys.append(item)
            if item.action_type == ActionTypeChoice.SALE:
                sales.append(item)
        withdrawals_replacing_buys = []
        deposits_replacing_sales = []
        for buy in buys:
            withdrawals_replacing_buys.append(
                Withdrawal(
                    portfolio=self._portfolio,
                    datetime=buy.datetime,
                    action_type=ActionTypeChoice.WITHDRAWAL,
                    redemption_nav_per_unit=1,
                    redeemed_units=buy.total_value,
                    broker=get_default_broker(),
                )
            )
        for sale in sales:
            deposits_replacing_sales.append(
                Deposit(
                    portfolio=self._portfolio,
                    datetime=sale.datetime,
                    action_type=ActionTypeChoice.DEPOSIT,
                    issued_units=1,
                    issuance_nav_per_unit=sale.total_value,
                    broker=get_default_broker(),
                )
            )
        return withdrawals_replacing_buys, deposits_replacing_sales

    @cached_property
    def cash_flow_actions(self):
        actions = super().cash_flow_actions
        replacing_withdrawals, deposits_replacing_sales = self._replacing_cashflows
        modified_actions = [*replacing_withdrawals, *deposits_replacing_sales]
        excluded_actions_id_set = self._excluded_actions_id_set
        for item in actions:
            if item.id not in excluded_actions_id_set:
                modified_actions.append(item)
        modified_actions = sorted(modified_actions, key=lambda x: x.datetime)
        return modified_actions

    @cached_property
    def derivative_actions(self):
        actions = super().derivative_actions
        modified_actions = []
        excluded_actions_id_set = self._excluded_actions_id_set
        for item in actions:
            if item.id not in excluded_actions_id_set:
                modified_actions.append(item)
        return modified_actions

    @cached_property
    def receivables(self):
        receivables = super().receivables
        modified_receivables = []
        for item in receivables:
            if item.security_id not in self._excluded_securities_id_set:
                modified_receivables.append(item)
        return modified_receivables

    @cached_property
    def derivative_security_changes(self):
        aggregated_security_changes = super().derivative_security_changes
        modified_security_changes = []
        for item in aggregated_security_changes:
            if item.security_id not in self._excluded_securities_id_set:
                modified_security_changes.append(item)
        return modified_security_changes

    @cached_property
    def owned_securities(self):
        securities = super().owned_securities
        modified_securities = []
        for item in securities:
            if item.id not in self._excluded_securities_id_set:
                modified_securities.append(item)
        return modified_securities

    @cached_property
    def stocks_security_changes(self):
        aggregated_security_changes = super().stocks_security_changes
        modified_security_changes = []
        for item in aggregated_security_changes:
            if item.security.id not in self._excluded_securities_id_set:
                modified_security_changes.append(item)
        return modified_security_changes

    @cached_property
    def balance_changes(self):
        balance_changes = list(
            BalanceChange.objects.filter(
                **self.filter_kwargs, datetime__lte=self.target_datetime
            )
        )
        modified_balance_changes = []
        excluded_actions_id_set = self._excluded_actions_id_set
        for item in balance_changes:
            if item.action_id not in excluded_actions_id_set:
                modified_balance_changes.append(item)
        withdrawals_replacing_buys, deposits_replacing_sales = self._replacing_cashflows
        for withdrawal in withdrawals_replacing_buys:
            modified_balance_changes.append(
                BalanceChange(
                    portfolio=self._portfolio,
                    datetime=withdrawal.datetime,
                    change_amount=withdrawal.get_net_cash_flow(),
                )
            )
        for deposit in deposits_replacing_sales:
            modified_balance_changes.append(
                BalanceChange(
                    portfolio=self._portfolio,
                    datetime=deposit.datetime,
                    change_amount=deposit.get_net_cash_flow(),
                )
            )
        modified_balance_changes = sorted(
            modified_balance_changes, key=lambda x: x.datetime
        )
        return modified_balance_changes

    @cached_property
    def unit_changes(self):
        unit_changes = super().unit_changes
        excluded_actions_id_set = self._excluded_actions_id_set
        withdrawals_replacing_buys, deposits_replacing_sales = self._replacing_cashflows
        modified_unit_changes = []
        for item in unit_changes:
            if item.action_id not in excluded_actions_id_set:
                modified_unit_changes.append(item)
        for withdrawal in withdrawals_replacing_buys:
            modified_unit_changes.append(
                UnitsChange(
                    portfolio=self._portfolio,
                    datetime=withdrawal.datetime,
                    volume_change=withdrawal.redeemed_units * -1,
                )
            )
        for deposit in deposits_replacing_sales:
            modified_unit_changes.append(
                UnitsChange(
                    portfolio=self._portfolio,
                    datetime=deposit.datetime,
                    volume_change=deposit.issued_units,
                )
            )
        modified_unit_changes = sorted(modified_unit_changes, key=lambda x: x.datetime)
        return modified_unit_changes

    @cached_property
    def security_sales_dict(self):
        sales_dict = super().security_sales_dict
        for sec in self._excluded_securities:
            sales_dict.pop(sec.id, None)
        return sales_dict

    @cached_property
    def nav_calculator(self):
        if self._portfolio:
            return PortfolioNAVCalculator(
                calculation_context=self,
                portfolio=self._portfolio,
            )
        return PortfolioManagerNAVCalculator(
            portfolio_manager=self._portfolio_manager,
            calculation_context=self,
        )

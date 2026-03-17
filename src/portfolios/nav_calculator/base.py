import logging
from dataclasses import dataclass
from functools import cache

from django.db.models import Q
from django.utils import timezone

from actions.models import ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
)
from portfolios.portfolio_calculation_context import CalculationContext
from securities.models import (
    Security,
)
from securities.models.security import OPTION_TYPES
from securities.price_v2 import Price
from securities.security_aggregation import SecurityAggregation
from securities.security_cache import SecurityRepository

logger = logging.getLogger('django')


@dataclass
class _OwnedSecurity:
    security: Security
    volume: int


class BaseNAVCalculator:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        target_datetime=None,
        calculation_context: CalculationContext = None,
    ):
        self.filter_of_changes = self._create_filter_of_changes()
        self.target_datetime = target_datetime or timezone.now()
        self.units = None
        self.balance = None
        self.value_of_receivables = None
        self.value_of_stocks = None
        self.value_of_derivatives = None
        self.value_of_stocks_minus_commission = None
        self.total_nav = None
        self.total_nav_minus_commission = None
        self.aum = None
        self.aum_minus_commission = None
        self.commission_calculator = CommissionCalculatorWithCache()
        self.calculation_context = calculation_context

    def _initialize_owned_securities_dict(self):
        owned_securities_dict = SecurityAggregation.get_traded_stocks_for_a_datetime(
            datetime=self.target_datetime,
            filter_kwargs=self.filter_of_changes,
            include_sold=True,
        )
        owned_securities = SecurityRepository().get_many_by_enigma_id(
            owned_securities_dict.keys()
        )
        return {sec.enigma_id: sec for sec in owned_securities}

    def _get_units_for_a_datetime(self, datetime):
        return sum(
            u_change.volume_change
            for u_change in filter(
                lambda unit_change: unit_change.datetime <= datetime,
                self.calculation_context.unit_changes,
            )
        )

    @cache
    def _get_balance_for_a_datetime(self, datetime):
        return sum(
            b_change.change_amount
            for b_change in filter(
                lambda balance_change: balance_change.datetime <= datetime,
                self.calculation_context.balance_changes,
            )
        )

    @cache
    def _get_receivables_total_value_for_a_datetime(self, datetime):
        target_receivables = list(
            filter(
                lambda x: x.datetime <= datetime, self.calculation_context.receivables
            )
        )
        return sum(
            receivable.get_discounted_value(datetime.date())
            for receivable in target_receivables
        )

    @cache
    def _get_value_of_stocks_for_a_datetime(self, datetime):
        owned_stocks_dict = self._get_owned_securities_for_a_datetime(
            datetime, self.calculation_context.stocks_security_changes
        )
        price = Price()
        return sum(
            (
                price.get_price_of_security_for_a_date(enigma_id, datetime.date())
                or Security.SECURITY_NOMINAL_PRICE
            )
            * owned_security.volume
            for enigma_id, owned_security in owned_stocks_dict.items()
        )

    @cache
    def _get_value_of_stocks_minus_commission_for_a_datetime(self, datetime):
        owned_stocks_dict = self._get_owned_securities_for_a_datetime(
            datetime, self.calculation_context.stocks_security_changes
        )
        owned_stocks_enigma_ids = list(owned_stocks_dict.keys())
        security_with_trade_market_map = {
            security_with_trade_market.enigma_id: security_with_trade_market
            for security_with_trade_market in self.calculation_context.owned_securities
            if security_with_trade_market.enigma_id in owned_stocks_enigma_ids
        }
        price = Price()
        total = 0
        for enigma_id, owned_security in owned_stocks_dict.items():
            value = (
                price.get_price_of_security_for_a_date(enigma_id, datetime.date())
                or Security.SECURITY_NOMINAL_PRICE
            ) * owned_security.volume

            commission_rate = (
                self.commission_calculator.calculate_commission_absolute_rate(
                    security_with_trade_market=security_with_trade_market_map[
                        enigma_id
                    ],
                    action_type=ActionTypeChoice.SALE,
                    date=datetime.date(),
                )
            )
            total += value * (1 - commission_rate)
        return total

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        raise NotImplementedError

    @cache
    def _get_value_of_securities_for_a_datetime(self, datetime):
        return (self._get_value_of_stocks_for_a_datetime(datetime) or 0) + (
            self._get_value_of_derivatives_for_a_datetime(datetime) or 0
        )

    @cache
    def get_total_nav_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        receivables_total_value = self._get_receivables_total_value_for_a_datetime(
            datetime
        )
        value_of_securities = self._get_value_of_securities_for_a_datetime(datetime)
        return value_of_securities + receivables_total_value + balance

    @cache
    def get_total_nav_minus_commission_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        receivables_total_value = self._get_receivables_total_value_for_a_datetime(
            datetime
        )
        value_of_stocks_minus_commission = (
            self._get_value_of_stocks_minus_commission_for_a_datetime(datetime)
        )
        value_of_derivatives = self._get_value_of_derivatives_for_a_datetime(datetime)
        return (
            value_of_stocks_minus_commission
            + value_of_derivatives
            + receivables_total_value
            + balance
        )

    @cache
    def _get_aum_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        total_nav = self.get_total_nav_for_a_datetime(datetime)
        aum = total_nav
        if balance < 0:
            aum = total_nav - balance

        return aum

    @cache
    def _get_aum_minus_commission_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        total_nav_minus_commission = self.get_total_nav_minus_commission_for_a_datetime(
            datetime
        )
        aum = total_nav_minus_commission
        if balance < 0:
            aum = total_nav_minus_commission - balance

        return aum

    def get_total_net_cash_flow(self, start_datetime):
        target_actions = filter(
            lambda x: start_datetime < x.datetime <= self.target_datetime,
            self.calculation_context.cash_flow_actions,
        )
        to_return = 0
        for item in target_actions:
            to_return += item.get_subclass_related_instance().get_net_cash_flow()
        return to_return

    def calculate_all(self):
        assert (
            self.target_datetime is not None
        ), 'target_date should be set in order to use calculate_all method'
        self.units = self._get_units_for_a_datetime(self.target_datetime)
        self.balance = self._get_balance_for_a_datetime(self.target_datetime)
        self.value_of_receivables = self._get_receivables_total_value_for_a_datetime(
            self.target_datetime
        )
        self.value_of_stocks = (
            self._get_value_of_stocks_for_a_datetime(self.target_datetime) or 0
        )
        self.value_of_stocks_minus_commission = (
            self._get_value_of_stocks_minus_commission_for_a_datetime(
                self.target_datetime
            )
            or 0
        )
        self.value_of_derivatives = (
            self._get_value_of_derivatives_for_a_datetime(self.target_datetime) or 0
        )
        self.total_nav = self.get_total_nav_for_a_datetime(self.target_datetime)
        self.total_nav_minus_commission = (
            self.get_total_nav_minus_commission_for_a_datetime(self.target_datetime)
        )
        self.aum = self._get_aum_for_a_datetime(self.target_datetime)
        self.aum_minus_commission = self._get_aum_minus_commission_for_a_datetime(
            self.target_datetime
        )

    def _get_owned_securities_for_a_datetime(self, datetime, security_change_qs):
        owned_securities_dict = {}
        for item in security_change_qs:
            if item.datetime > datetime:
                continue
            if item.security.enigma_id in owned_securities_dict:
                owned_securities_dict[
                    item.security.enigma_id
                ].volume += item.volume_change
            else:
                owned_securities_dict[item.security.enigma_id] = _OwnedSecurity(
                    security=item.security, volume=item.volume_change
                )
        return owned_securities_dict

    def _create_filter_of_changes(self):
        raise NotImplementedError

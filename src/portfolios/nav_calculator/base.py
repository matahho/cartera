import logging
from bisect import bisect_right
from dataclasses import dataclass
from functools import cache

from django.db.models import Q

from actions.models import ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
)
from securities.models import (
    Security,
)
from securities.models.security import OPTION_TYPES
from securities.price_v2 import Price

logger = logging.getLogger('django')


@dataclass
class _OwnedSecurity:
    security: Security
    volume: int


@dataclass
class NAVComponents:
    units: int
    balance: int
    value_of_receivables: int
    value_of_stocks: int
    value_of_derivatives: int
    value_of_stocks_minus_commission: int
    total_nav: int
    total_nav_minus_commission: int
    aum: int
    aum_minus_commission: int


class BaseNAVCalculator:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        calculation_context,
    ):
        self.filter_of_changes = self._create_filter_of_changes()
        self.commission_calculator = CommissionCalculatorWithCache()
        self.calculation_context = calculation_context

    def _get_units_for_a_datetime(self, datetime):
        return self._get_cumulative_value_for_a_datetime(
            cumulative_data=self._get_units_cumulative_data(),
            datetime=datetime,
        )

    @cache
    def _get_balance_for_a_datetime(self, datetime):
        return self._get_cumulative_value_for_a_datetime(
            cumulative_data=self._get_balance_cumulative_data(),
            datetime=datetime,
        )

    @cache
    def _get_balance_cumulative_data(self):
        return self._build_cumulative_data(
            items=self.calculation_context.balance_changes,
            value_getter=lambda balance_change: balance_change.change_amount,
        )

    @cache
    def _get_units_cumulative_data(self):
        return self._build_cumulative_data(
            items=self.calculation_context.unit_changes,
            value_getter=lambda unit_change: unit_change.volume_change,
        )

    @cache
    def _get_cash_flow_cumulative_data(self):
        return self._build_cumulative_data(
            items=self.calculation_context.cash_flow_actions,
            value_getter=lambda cash_flow_action: cash_flow_action.get_subclass_related_instance().get_net_cash_flow(),
        )

    def _build_cumulative_data(self, items, value_getter):
        sorted_items = sorted(items, key=lambda item: item.datetime)
        datetimes = []
        cumulative_values = []
        current_datetime = None
        current_value = 0
        cumulative_value = 0

        for item in sorted_items:
            item_datetime = item.datetime
            if current_datetime != item_datetime:
                if current_datetime is not None:
                    cumulative_value += current_value
                    datetimes.append(current_datetime)
                    cumulative_values.append(cumulative_value)
                current_datetime = item_datetime
                current_value = 0
            current_value += value_getter(item)

        if current_datetime is not None:
            cumulative_value += current_value
            datetimes.append(current_datetime)
            cumulative_values.append(cumulative_value)

        return datetimes, cumulative_values

    def _get_cumulative_value_for_a_datetime(self, cumulative_data, datetime):
        datetimes, cumulative_values = cumulative_data
        index = bisect_right(datetimes, datetime) - 1
        if index < 0:
            return 0
        return cumulative_values[index]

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

    def get_total_net_cash_flow(self, start_datetime, target_datetime):
        return self._get_cumulative_value_for_a_datetime(
            cumulative_data=self._get_cash_flow_cumulative_data(),
            datetime=target_datetime,
        ) - self._get_cumulative_value_for_a_datetime(
            cumulative_data=self._get_cash_flow_cumulative_data(),
            datetime=start_datetime,
        )

    def calculate_all_for_a_datetime(self, datetime):
        return NAVComponents(
            units=self._get_units_for_a_datetime(datetime),
            balance=self._get_balance_for_a_datetime(datetime),
            value_of_receivables=self._get_receivables_total_value_for_a_datetime(
                datetime
            ),
            value_of_stocks=self._get_value_of_stocks_for_a_datetime(datetime) or 0,
            value_of_stocks_minus_commission=(
                self._get_value_of_stocks_minus_commission_for_a_datetime(datetime) or 0
            ),
            value_of_derivatives=(
                self._get_value_of_derivatives_for_a_datetime(datetime) or 0
            ),
            total_nav=self.get_total_nav_for_a_datetime(datetime),
            total_nav_minus_commission=(
                self.get_total_nav_minus_commission_for_a_datetime(datetime)
            ),
            aum=self._get_aum_for_a_datetime(datetime),
            aum_minus_commission=self._get_aum_minus_commission_for_a_datetime(
                datetime
            ),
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

import datetime
from dataclasses import dataclass, fields

from actions.models import ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from portfolios.models import Portfolio
from securities.exceptions import CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket, Security
from securities.price_v2 import Price


@dataclass
class SecurityPerformance:
    portfolio: Portfolio
    security_with_trade_market: SecurityWithTradeMarket
    target_datetime: datetime.datetime
    rehydrated_at: datetime.datetime | None = None

    cost: int = 0
    total_volume: int = 0
    total_tradable_volume: int = 0
    total_non_tradable_volume: int = 0
    bought_volume_since_first_action: int = 0
    bought_value_since_first_action: int = 0

    sold_volume: int = 0
    sold_value: int = 0
    sold_cost: int = 0

    sold_volume_since_first_action: int = 0
    sold_value_since_first_action: int = 0
    sold_cost_since_first_action: int = 0

    total_spent_since_first_action: int = 0

    dps: int = 0
    dps_since_first_action: int = 0
    investment_yield: int = 0
    investment_yield_since_first_action: int = 0

    _close_price: int | None = None
    _yesterday_price: int | None = None

    def validate(self):
        missing = [f.name for f in fields(self) if getattr(self, f.name) is None]

        if missing:
            raise ValueError(f"These fields are still None: {', '.join(missing)}")

        return self

    @property
    def cost_per_share(self):
        return self.cost / self.total_volume if self.total_volume != 0 else 0

    @property
    def average_sold_price(self):
        if self.sold_volume <= 0:
            return 0

        return self.sold_value / self.sold_volume

    @property
    def average_sold_price_since_start(self) -> int:
        sold_volume_since_start = self.sold_volume_since_first_action
        if sold_volume_since_start <= 0:
            return 0
        return int(self.sold_value_since_first_action / sold_volume_since_start)

    def _get_sale_commission_rate(self):
        if hasattr(self, '_cached_commission_rate') and self._cached_commission_rate:
            return self._cached_commission_rate
        commission_calculator = CommissionCalculatorWithCache()
        try:
            self._cached_commission_rate = (
                commission_calculator.calculate_commission_absolute_rate(
                    security_with_trade_market=self.security_with_trade_market,
                    action_type=ActionTypeChoice.SALE,
                    date=self.target_datetime.date(),
                )
            )
        except CommissionDoesNotExists:
            return DEFAULT_COMMISSIONS.get(
                self.security_with_trade_market.security_type,
                DEFAULT_COMMISSIONS['default'],
            )[ActionTypeChoice.SALE]
        return self._cached_commission_rate

    @property
    def value_minus_commission(self) -> int:
        return self.value * (1 - self._get_sale_commission_rate())

    @property
    def value(self) -> int:
        return int(self.total_volume * self.close_price)

    @property
    def break_even_price(self) -> int:
        return round(self.cost_per_share / (1 - self._get_sale_commission_rate()))

    @property
    def held_security_profit(self) -> int:
        return self.value_minus_commission - self.cost

    @property
    def profit_from_held_securities_percentage(self) -> float:
        return (self.held_security_profit / self.cost * 100) if self.cost != 0 else 0

    @property
    def sold_value_minus_commission(self) -> int:
        return int(self.sold_value * (1 - self._get_sale_commission_rate()))

    @property
    def profit_from_sold_securities(self) -> int:
        return self.sold_value_minus_commission - (
            self.cost_per_share * self.sold_volume
        )

    @property
    def total_profit(self) -> int:
        return (
            self.profit_from_sold_securities
            + self.held_security_profit
            + self.dps
            + self.investment_yield
        )

    @property
    def sold_value_minus_commission_since_start(self) -> int:
        return int(
            self.sold_value_since_first_action * (1 - self._get_sale_commission_rate())
        )

    @property
    def profit_from_sold_securities_minus_commission_since_start(self) -> int:
        return self.sold_value_since_first_action - self.sold_cost_since_first_action

    @property
    def total_profit_since_start(self) -> int:
        return (
            self.held_security_profit
            + self.profit_from_sold_securities_minus_commission_since_start
            + self.dps_since_first_action
            + self.investment_yield_since_first_action
        )

    @property
    def today_profit(self) -> int:
        return (self.value - (self.total_volume * self.yesterday_price)) * (
            1 - self._get_sale_commission_rate()
        )

    @property
    def total_profit_percentage(self) -> float:
        return (
            self.total_profit_since_start / self.total_spent_since_first_action * 100
            if self.total_spent_since_first_action
            else 0
        )

    @property
    def sale_pnl(self):
        return self.sold_value - self.sold_cost

    @property
    def sale_pnl_since_first_action(self):
        return self.sold_value_since_first_action - self.sold_cost_since_first_action

    @property
    def close_price(self) -> int:
        if self._close_price:
            return self._close_price
        return (
            Price().get_price_of_security_for_a_date(
                self.security_with_trade_market.enigma_id, self.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    @property
    def yesterday_price(self) -> int:
        if self._yesterday_price:
            return self._yesterday_price
        return (
            Price().get_yesterday_price_of_security_for_a_date(
                self.security_with_trade_market.enigma_id, self.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    def reset_last_open_position_values(self):
        self.cost = 0
        self.sold_volume = 0
        self.sold_value = 0
        self.sold_cost = 0
        self.dps = 0
        self.investment_yield = 0

    def get_rehydrated_at(self):
        if not self.rehydrated_at:
            self.rehydrated_at = self.portfolio.get_min_rehydration_datetime()
        return self.rehydrated_at

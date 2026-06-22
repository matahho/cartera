import datetime as dt
from dataclasses import dataclass
from typing import Literal

from actions.models import ActionTypeChoice


@dataclass
class PTDTradeEntry:
    security_name: str
    symbol: str
    broker_name: str
    cost_before_sale: int
    held_volume_before_action: int
    datetime: dt.datetime
    action_type: Literal[(ActionTypeChoice.BUY.value, ActionTypeChoice.SALE.value)]
    security_type: str
    trading_market_name: str
    industry_name: str
    volume: int
    cashback_amount: int
    broker_fee: int
    exchange_fee: int
    tax_fee: int
    net_value: int
    net_pnl: int | None = None
    gross_pnl: int | None = None
    gross_value: int | None = None
    gross_average_value: int | None = None
    net_average_value: int | None = None
    total_fee: int | None = None
    cost_per_share_before_sale: int | None = None

    def __post_init__(self):
        self.total_fee = self.broker_fee + self.exchange_fee + self.tax_fee
        self.gross_value = self.net_value + (
            self.total_fee * (-1 if self.action_type == ActionTypeChoice.BUY else 1)
        )
        self.gross_average_value = self.gross_value / self.volume if self.volume else 0
        self.net_average_value = self.net_value / self.volume if self.volume else 0
        self.cost_per_share_before_sale = (
            self.cost_before_sale / self.held_volume_before_action
            if self.held_volume_before_action
            else 0
        )
        self.net_pnl = (
            (self.net_average_value - self.cost_per_share_before_sale) * self.volume
            if self.action_type == ActionTypeChoice.SALE
            else 0
        )
        self.gross_pnl = (
            (self.gross_average_value - self.cost_per_share_before_sale) * self.volume
            if self.action_type == ActionTypeChoice.SALE
            else 0
        )

    def __add__(self, other):
        if not isinstance(other, PTDTradeEntry):
            raise TypeError
        if self.symbol != other.symbol:
            raise ValueError('Cannot add two instances of different symbols')
        if self.action_type != other.action_type:
            raise ValueError('Cannot add two instances of different action_type')

        self.volume += other.volume
        self.broker_fee += other.broker_fee
        self.exchange_fee += other.exchange_fee
        self.tax_fee += other.tax_fee
        self.cashback_amount += other.cashback_amount
        self.net_value += other.net_value
        self.net_pnl += other.net_pnl
        self.gross_pnl += other.gross_pnl
        self.gross_value += other.gross_value
        self.gross_average_value = (
            (self.gross_value + other.gross_value) / (self.volume + other.volume)
            if (self.volume + other.volume)
            else 0
        )
        self.net_average_value = (
            (self.net_value + other.net_value) / (self.volume + other.volume)
            if (self.volume + other.volume)
            else 0
        )
        self.total_fee += other.total_fee
        return self

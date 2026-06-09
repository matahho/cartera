from django.db import models

from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from securities.models.security import SecurityTypeChoices
from securities.reports.ptd_trades.creators.option_ptd_trades_creator import (
    OptionPTDTradeEntryCreator,
)
from securities.reports.ptd_trades.creators.stock_ptd_trades_creator import (
    StockPTDTradeEntryCreator,
)
from securities.reports.ptd_trades.creators.stock_right_ptd_trades_creator import (
    StockRightPTDTradeEntryCreator,
)


class AggregatePTDTradesChoices(models.TextChoices):
    ORDER = 'order'
    DAY = 'day'
    SECURITY = 'security'
    BROKER = 'broker'


class PTDTrades:
    def __init__(
        self,
        security_with_trade_market_list,
        portfolio,
        start_date,
        end_date,
        aggregate_by=AggregatePTDTradesChoices.ORDER,
    ):
        self.security_with_trade_market_list = security_with_trade_market_list
        self.portfolio = portfolio
        self.start_date = start_date
        self.start_datetime = get_timezone_adjusted_min_datetime_of_a_date(
            self.start_date
        )
        self.end_date = end_date
        self.end_datetime = get_timezone_adjusted_max_datetime_of_a_date(self.end_date)
        self.aggregate_by = aggregate_by

    def get_report(self):
        stock_rights = []
        stocks = []
        options = []

        for item in self.security_with_trade_market_list:
            if item.security_type == SecurityTypeChoices.STOCK_RIGHT:
                stock_rights.append(item)
                continue
            if item.security_type == SecurityTypeChoices.OPTION:
                options.append(item)
                continue
            stocks.append(item)

        stock_right_ptd_trades_entries = (
            StockRightPTDTradeEntryCreator(
                portfolio=self.portfolio,
                start_date=self.start_date,
                end_date=self.end_date,
                aggregate_by=self.aggregate_by,
                security_with_trade_market_list=stock_rights,
            ).create_and_get_ptd_trade_entries()
            if stock_rights
            else []
        )
        stock_ptd_trades_entries = (
            StockPTDTradeEntryCreator(
                portfolio=self.portfolio,
                start_date=self.start_date,
                end_date=self.end_date,
                aggregate_by=self.aggregate_by,
                security_with_trade_market_list=stocks,
            ).create_and_get_ptd_trade_entries()
            if stocks
            else []
        )
        option_ptd_trades_entries = (
            OptionPTDTradeEntryCreator(
                portfolio=self.portfolio,
                start_date=self.start_date,
                end_date=self.end_date,
                aggregate_by=self.aggregate_by,
                security_with_trade_market_list=options,
            ).create_and_get_ptd_trade_entries()
            if options
            else []
        )

        return [
            *stock_ptd_trades_entries,
            *stock_right_ptd_trades_entries,
            *option_ptd_trades_entries,
        ]

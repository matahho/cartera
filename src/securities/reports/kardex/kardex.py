import logging

from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from securities.models.security import SecurityTypeChoices, OPTION_TYPES
from securities.reports.kardex.enrichers.option_kardex_enricher import (
    OptionKardexEntryEnricher,
)
from securities.reports.kardex.enrichers.stock_kardex_enricher import (
    StockKardexEntryEnricher,
)
from securities.reports.kardex.enrichers.stock_right_kardex_enricher import (
    StockRightKardexEntryEnricher,
)
from securities.reports.kardex.kardex_entry import KardexEntry

logger = logging.getLogger('django')


class Kardex:
    """
    NOTE: In international finance Kardex refers to each individual row for a security,
    but in Iran finance Kardex is referred to the entire list of rows,
    so we decided to choose Kardex for the collection and KardexEntry for each individual row.
    """

    def __init__(
        self, portfolio, security_with_trade_market_list, start_date, end_date
    ):
        self.portfolio = portfolio
        self.security_list = security_with_trade_market_list
        self.start_date = start_date
        self.start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        self.end_date = end_date
        self.end_datetime = get_timezone_adjusted_max_datetime_of_a_date(end_date)
        self._result = None

    def _calculate_kardexes(self):
        stock_rights = []
        stocks = []
        options = []

        for item in self.security_list:
            if item.security_type == SecurityTypeChoices.STOCK_RIGHT:
                stock_rights.append(item)
                continue
            if item.security_type in OPTION_TYPES:
                options.append(item)
                continue
            stocks.append(item)

        enricher_common_kwargs = {
            'portfolio': self.portfolio,
            'start_date': self.start_date,
            'end_date': self.end_date,
        }
        stock_kardexes = StockKardexEntryEnricher(
            kardex_entries=[
                KardexEntry(
                    security=sec,
                    start_date=self.start_date,
                    end_date=self.end_date,
                    start_dps=0,
                )
                for sec in stocks
            ],
            **enricher_common_kwargs,
        ).get_enriched_kardex_entries()
        stock_right_kardexes = StockRightKardexEntryEnricher(
            kardex_entries=[
                KardexEntry(
                    security=sec,
                    start_date=self.start_date,
                    end_date=self.end_date,
                    start_dps=0,
                )
                for sec in stock_rights
            ],
            **enricher_common_kwargs,
        ).get_enriched_kardex_entries()
        option_kardexes = OptionKardexEntryEnricher(
            kardex_entries=[
                KardexEntry(
                    security=sec,
                    start_date=self.start_date,
                    end_date=self.end_date,
                    start_dps=0,
                )
                for sec in options
            ],
            **enricher_common_kwargs,
        ).get_enriched_kardex_entries()
        return [*stock_kardexes, *stock_right_kardexes, *option_kardexes]

    def calculate_and_get_kardexes(self):
        if self._result is None:
            self._result = self._calculate_kardexes()
        return self._result

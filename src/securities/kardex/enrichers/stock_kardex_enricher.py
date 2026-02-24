from collections import defaultdict

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from receivables.models import Receivable, ReceivableTypeChoice
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models import SecurityWithTradeMarket
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.kardex.enrichers.base import BaseKardexEntryEnricher
from securities.kardex.kardex_entry import KardexEntry
from securities.security_performance import SecurityPerformance
from securities.utils import STOCK_RIGHT_SYMBOL_LAST_CHAR
from securities.visitors import StockPerformanceActionVisitor
import logging

logger = logging.getLogger('django')


class StockKardexEntryEnricher(BaseKardexEntryEnricher):
    QUERY_UTIL_CLASS = StockQueryUtils
    ACTION_VISITOR_CLASS = StockPerformanceActionVisitor

    def get_enriched_kardex_entries(self):
        stocks = self.security_list
        stock_actions = self.QUERY_UTIL_CLASS.get_related_actions_for_a_portfolio(
            self.portfolio,
            stocks,
            self.end_datetime,
        )
        stock_action_map = defaultdict(list)
        for item in stock_actions:
            try:
                sec = self.QUERY_UTIL_CLASS.get_related_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning("Invalid action for stock '%s'", item)
                continue
            stock_action_map[sec.id].append(item)

        visitor_map = {
            sec.id: StockPerformanceActionVisitor(
                {'portfolio': self.portfolio},
                security_performance=SecurityPerformance(
                    portfolio=self.portfolio,
                    security_with_trade_market=sec,
                    target_datetime=self.end_datetime,
                ),
            )
            for sec in stocks
        }
        receivables = (
            Receivable.objects.filter(
                portfolio=self.portfolio,
                datetime__lte=self.end_datetime,
                security__in=stocks,
                type=ReceivableTypeChoice.dps,
            )
            .prefetch_related(
                'causal_action',
                'causal_action__dps',
            )
            .select_related(
                'checkout_and_deposit',
                'checkout_and_withdrawal',
            )
            .order_by('datetime')
        )
        dps_map_at_start = defaultdict(int)
        for dps_receivable in receivables:
            if dps_receivable.datetime > self.start_datetime:
                break
            if not dps_receivable.get_is_checked_out_at_a_datetime(self.start_datetime):
                dps_map_at_start[
                    dps_receivable.security_id
                ] += dps_receivable.get_amount()

        kardex_data_map = {
            stock.id: KardexEntry(
                security=stock,
                start_date=self.start_date,
                end_date=self.end_date,
                start_dps=dps_map_at_start[stock.id],
            )
            for stock in stocks
        }

        self._enrich_with_visitor_data(
            kardex_data_map, stocks, stock_action_map, visitor_map
        )
        self._enrich_with_capital_raise_data(kardex_data_map)
        self._enrich_with_dps_data(kardex_data_map, receivables)
        result = list(kardex_data_map.values())
        for kardex_data in result:
            kardex_data.validate()
        return result

    def _enrich_with_capital_raise_data(self, kardex_data_map):
        stocks = self.security_list
        capital_raises = list(
            CapitalRaise.objects.filter(
                portfolio=self.portfolio,
                security__in=stocks,
                datetime__gt=self.start_datetime,
                datetime__lte=self.end_datetime,
            ).order_by('datetime')
        )

        stock_rights = SecurityWithTradeMarket.objects.filter(
            symbol__in=[stock.symbol + STOCK_RIGHT_SYMBOL_LAST_CHAR for stock in stocks]
        )

        stock_right_to_stock_map = {}
        for item in stock_rights:
            try:
                stock = next(
                    filter(
                        lambda security: security.symbol == item.symbol[:-1],
                        stocks,
                    )
                )
                stock_right_to_stock_map[item.id] = stock
            except StopIteration:
                continue

        self._enrich_with_bonus_shares(kardex_data_map, capital_raises)
        self._enrich_with_received_stock_rights(capital_raises, kardex_data_map)
        self._enrich_with_bought_stock_rights(
            kardex_data_map, stock_rights, stock_right_to_stock_map
        )

    def _enrich_with_received_stock_rights(self, capital_raises, kardex_data_map):
        received_stock_rights_map = defaultdict(int)
        for cap in capital_raises:
            received_stock_rights_map[
                cap.security_id
            ] += cap.get_issued_stock_right_volume()

        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.received_stock_rights = received_stock_rights_map[sec_id]

    def _enrich_with_bonus_shares(self, kardex_data_map, capital_raises):
        bonus_shares_map = defaultdict(int)
        for cap in capital_raises:
            bonus_shares_map[cap.security_id] += cap.get_issued_bonus_share_volume()
        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.bonus_shares = bonus_shares_map[sec_id]

    def _enrich_with_bought_stock_rights(
        self, kardex_data_map, stock_rights, stock_right_to_stock_map
    ):
        bought_stock_rights_map = defaultdict(int)
        bought_stock_rights = Buy.objects.filter(
            portfolio=self.portfolio,
            datetime__gt=self.start_datetime,
            datetime__lte=self.end_datetime,
            security__in=stock_rights,
        )
        for buy in bought_stock_rights:
            stock = stock_right_to_stock_map.get(buy.security_id)
            if stock:
                bought_stock_rights_map[stock.id] += buy.volume
        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.bought_stock_rights = bought_stock_rights_map[sec_id]

    def _enrich_with_dps_data(self, kardex_data_map, receivables):
        dps_map_in_period = defaultdict(int)
        checked_out_dps_map_in_period = defaultdict(int)
        for dps_receivable in receivables:
            if dps_receivable.datetime > self.start_datetime:
                dps_map_in_period[
                    dps_receivable.security_id
                ] += dps_receivable.get_amount()
                if dps_receivable.get_checkout_action() is not None:
                    checked_out_dps_map_in_period[
                        dps_receivable.security_id
                    ] += dps_receivable.get_amount()

        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.dps = dps_map_in_period[sec_id]
            kardex_data.checked_out_dps = checked_out_dps_map_in_period[sec_id]

import logging
from collections import defaultdict

from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.security_performance import SecurityPerformance

logger = logging.getLogger('django')


class BaseKardexEntryEnricher:
    QUERY_UTIL_CLASS = None
    ACTION_VISITOR_CLASS = None

    def __init__(self, portfolio, start_date, end_date, kardex_entries):
        self.portfolio = portfolio
        self.kardex_entries = kardex_entries
        self.security_list = [item.security for item in self.kardex_entries]
        self.start_date = start_date
        self.start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        self.end_date = end_date
        self.end_datetime = get_timezone_adjusted_max_datetime_of_a_date(end_date)

    def get_enriched_kardex_entries(self):
        actions = self.QUERY_UTIL_CLASS.get_related_actions_for_a_portfolio(
            self.portfolio,
            self.security_list,
            self.end_datetime,
        )
        action_map = defaultdict(list)
        for item in actions:
            try:
                sec = self.QUERY_UTIL_CLASS.get_related_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning("Invalid action for stock '%s'", item)
                continue
            action_map[sec.id].append(item)

        visitor_map = {
            sec.id: self.ACTION_VISITOR_CLASS(
                {'portfolio': self.portfolio},
                security_performance=SecurityPerformance(
                    security_with_trade_market=sec,
                    portfolio=self.portfolio,
                    target_datetime=self.end_datetime,
                ),
            )
            for sec in self.security_list
        }

        security_kardex_entry_map = {
            kardex_entry.security.id: kardex_entry
            for kardex_entry in self.kardex_entries
        }

        self._enrich_with_visitor_data(
            security_kardex_entry_map,
            self.security_list,
            action_map,
            visitor_map,
        )
        self._enrich_with_capital_raise_data(security_kardex_entry_map)
        self._enrich_with_dps_data(security_kardex_entry_map, [])
        result = list(security_kardex_entry_map.values())
        for kardex_data in result:
            kardex_data.validate()
        return result

    def _enrich_with_visitor_data(
        self, kardex_data_map, securities, security_action_map, visitor_map
    ):
        for sec in securities:
            actions = security_action_map.get(sec.id, [])
            visitor = visitor_map[sec.id]
            for action in actions:
                if action.datetime >= self.start_datetime:
                    break
                action.accept(visitor)

            kardex = kardex_data_map[sec.id]
            kardex.start_volume = visitor.security_performance.total_volume
            kardex.start_cost = visitor.security_performance.cost

            visitor.security_performance.bought_volume_since_first_action = 0
            visitor.security_performance.bought_value_since_first_action = 0
            visitor.security_performance.sold_volume_since_first_action = 0
            visitor.security_performance.sold_value_since_first_action = 0
            visitor.security_performance.sold_cost_since_first_action = 0
            visitor.security_performance.sold_cost = 0

            for action in actions:
                if action.datetime >= self.start_datetime:
                    action.accept(visitor)

            kardex = kardex_data_map[sec.id]
            performance = visitor.security_performance
            kardex.bought_volume = performance.bought_volume_since_first_action
            kardex.bought_value = performance.bought_value_since_first_action
            kardex.sold_volume = performance.sold_volume_since_first_action
            kardex.sold_value = performance.sold_value_since_first_action
            kardex.end_volume = performance.total_volume
            kardex.end_cost = performance.cost
            kardex.sold_cost = performance.sold_cost_since_first_action
            kardex.sale_net_pnl = performance.sale_pnl_since_first_action

    def _enrich_with_capital_raise_data(self, kardex_data_map):
        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.bonus_shares = 0
            kardex_data.received_stock_rights = 0
            kardex_data.bought_stock_rights = 0

    def _enrich_with_dps_data(self, kardex_data_map, receivables):
        for sec_id, kardex_data in kardex_data_map.items():
            kardex_data.dps = 0
            kardex_data.checked_out_dps = 0

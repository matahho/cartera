import logging
from collections import defaultdict

from actions.models import ActionTypeChoice
from brokers.repository import BrokerRepository
from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.industry_cache import IndustryRepository
from securities.reports.ptd_trades.ptd_trade_entry import PTDTradeEntry
from securities.repository import SecurityRepository
from securities.security_performance import SecurityPerformance

logger = logging.getLogger('django')


class BasePTDTradeEntryCreator:
    QUERY_UTIL_CLASS = None
    ACTION_VISITOR_CLASS = None

    def __init__(
        self,
        portfolio,
        start_date,
        end_date,
        aggregate_by,
        security_with_trade_market_list,
    ):
        self.portfolio = portfolio
        self.security_list = security_with_trade_market_list
        self.start_date = start_date
        self.start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        self.end_date = end_date
        self.end_datetime = get_timezone_adjusted_max_datetime_of_a_date(end_date)
        self.aggregate_by = aggregate_by

    def create_and_get_ptd_trade_entries(self) -> list[PTDTradeEntry]:
        action_before_start = self.QUERY_UTIL_CLASS.get_related_actions_for_a_portfolio(
            self.portfolio, self.security_list, self.end_datetime
        )
        action_map = defaultdict(list)
        for item in action_before_start:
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
        return self._create_ptd_trade_entries(
            self.security_list, action_map, visitor_map
        )

    def _create_ptd_trade_entries(self, securities, security_action_map, visitor_map):
        sec_repo = SecurityRepository()
        broker_repo = BrokerRepository()
        ptd_trade_entries = dict()
        for sec in securities:
            actions = security_action_map.get(sec.id, [])
            visitor = visitor_map[sec.id]
            for action in actions:
                if action.datetime >= self.start_datetime and action.action_type in [
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                ]:
                    action.security = sec_repo.get_by_id(action.security_id)
                    action.broker = broker_repo.get_by_id(action.broker_id)
                    visitor = visitor_map[action.security.id]
                    performance: SecurityPerformance = visitor.security_performance
                    aggregation_key = self._get_aggregation_key(action)
                    new_entry = PTDTradeEntry(
                        security_name=action.security.name,
                        symbol=action.security.symbol,
                        broker_name=action.broker.name,
                        cost_before_sale=performance.cost,
                        held_volume_before_action=visitor.security_performance.total_volume,
                        datetime=action.datetime,
                        action_type=action.action_type,
                        security_type=action.security.security_type,
                        trading_market_name=action.security.get_trade_market(
                            action.datetime.date()
                        ),
                        industry_name=IndustryRepository().get_name(
                            action.security.industry_code
                        ),
                        volume=action.volume,
                        cashback_amount=action.cashback_amount,
                        broker_fee=action.brokers_commission_amount,
                        exchange_fee=action.get_exchange_fee(),
                        tax_fee=action.tax_commission_amount,
                        net_value=action.total_value,
                    )
                    if aggregation_key not in ptd_trade_entries:
                        ptd_trade_entries[aggregation_key] = new_entry
                    else:
                        ptd_trade_entries[aggregation_key] += new_entry
                action.accept(visitor)
        return list(ptd_trade_entries.values())

    def _get_aggregation_key(self, action):
        from securities.reports.ptd_trades.ptd_trades import AggregatePTDTradesChoices

        if self.aggregate_by == AggregatePTDTradesChoices.SECURITY:
            return action.security.id, action.action_type
        if self.aggregate_by == AggregatePTDTradesChoices.BROKER:
            return action.security.id, action.broker_id, action.action_type
        if self.aggregate_by == AggregatePTDTradesChoices.ORDER:
            return (
                action.security.id,
                action.action_type,
                action.datetime,
            )
        if self.aggregate_by == AggregatePTDTradesChoices.DAY:
            return action.security.id, action.action_type, action.datetime.date()
        raise ValueError('Invalid aggregation key')

import datetime

import pytz
from django.conf import settings

from securities.models import SecurityChange, SecurityAggregation, Security
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)
from securities.price_v2 import Price


class SecurityVolumeTrend:
    def __init__(
        self,
        security_with_trade_market,
        portfolio,
        start_datetime,
        end_datetime,
        performance_strategy,
    ):
        self.security_with_trade_market = security_with_trade_market
        self.portfolio = portfolio
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime
        self.performance_strategy = performance_strategy
        self._actions = None
        self._security_changes = None
        self._trend = None

    def _generate_and_get_security_changes(self):
        if self._security_changes is not None:
            return self._security_changes

        self._security_changes = list(
            SecurityChange.objects.filter(
                portfolio=self.portfolio,
                security=self.security_with_trade_market,
                datetime__lte=self.end_datetime,
            ).order_by('datetime')
        )
        return self._security_changes

    def _generate_and_get_actions(self):
        if self._actions is not None:
            return self._actions
        epoch_time = datetime.datetime(1970, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        self._actions = self.performance_strategy.get_queryset(
            start_datetime=epoch_time
        )
        return self._actions

    def get_trend(
        self,
    ) -> list[dict]:
        if self._trend is not None:
            return self._trend

        actions = self._generate_and_get_actions()
        if not actions:
            return []
        (
            actions_before_first_day,
            actions_since_first_day,
        ) = self._organize_actions_for_calculation(actions)

        visitor = self.performance_strategy.get_performance_visitor()

        price = Price()
        close_price_dict = price.get_close_price_of_a_security_for_a_range_date(
            self.security_with_trade_market.enigma_id,
            self.start_datetime.date(),
            self.end_datetime.date(),
        )

        yesterday_price_dict = price.get_yesterday_price_of_a_security_for_a_range_date(
            self.security_with_trade_market.enigma_id,
            self.start_datetime.date(),
            self.end_datetime.date(),
        )

        for action in actions_before_first_day:
            action.accept(visitor)

        trend = []
        for action in actions_since_first_day:
            volume_before = visitor.volume
            action.accept(visitor)
            volume_change = visitor.volume - volume_before
            aggregation = SecurityAggregation(
                portfolio=self.portfolio,
                security=self.security_with_trade_market,
                total_tradable_volume=visitor.volume,
                total_non_tradable_volume=0,
            )
            performance = SecurityPerformanceWithDateTime(
                cost=visitor.cost,
                sold_value=visitor.sold_value,
                sold_volume=visitor.sold_volume,
                sold_value_since_start=visitor.sold_value_since_first_action,
                sold_volume_since_start=visitor.sold_volume_since_first_action,
                security_aggregation=aggregation,
            )
            date = action.datetime.date()
            close_price = (
                close_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )
            yesterday_price = (
                yesterday_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )
            performance.set_required_data(
                action.datetime,
                close_price=int(close_price),
                yesterday_price=int(yesterday_price),
                dps=visitor.dps,
                investment_yield=visitor.investment_yield,
            )
            performance.set_security_with_trade_market(self.security_with_trade_market)
            performance.set_total_spent(visitor.total_spent_since_first_action)
            trend.append(
                {
                    'action': action,
                    'performance': performance,
                    'volume_change': volume_change,
                }
            )

        self._trend = trend
        return self._trend

    def _organize_actions_for_calculation(self, actions):
        actions_before_first_day = []
        actions_since_first_day = []
        for action in actions:
            if action.datetime < self.start_datetime:
                actions_before_first_day.append(action)
            else:
                actions_since_first_day.append(action)
        return actions_before_first_day, actions_since_first_day

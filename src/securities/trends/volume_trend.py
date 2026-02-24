from django.conf import settings

from securities.models import SecurityChange, Security
from securities.price_v2 import Price
from securities.security_performance import SecurityPerformance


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
        self._actions = self.performance_strategy.get_queryset()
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
            volume_before = visitor.security_performance.total_volume
            action.accept(visitor)
            volume_change = visitor.security_performance.total_volume - volume_before
            date = action.datetime.date()
            close_price = (
                close_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )
            yesterday_price = (
                yesterday_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )

            performance = SecurityPerformance(
                portfolio=visitor.security_performance.portfolio,
                security_with_trade_market=visitor.security_performance.security_with_trade_market,
                target_datetime=action.datetime,
                cost=visitor.security_performance.cost,
                total_volume=visitor.security_performance.total_volume,
                total_tradable_volume=visitor.security_performance.total_tradable_volume,
                total_non_tradable_volume=visitor.security_performance.total_non_tradable_volume,
                bought_volume_since_first_action=visitor.security_performance.bought_volume_since_first_action,
                bought_value_since_first_action=visitor.security_performance.bought_value_since_first_action,
                sold_volume=visitor.security_performance.sold_volume,
                sold_value=visitor.security_performance.sold_value,
                sold_cost=visitor.security_performance.sold_cost,
                sold_volume_since_first_action=visitor.security_performance.sold_volume_since_first_action,
                sold_value_since_first_action=visitor.security_performance.sold_value_since_first_action,
                sold_cost_since_first_action=visitor.security_performance.sold_cost_since_first_action,
                total_spent_since_first_action=visitor.security_performance.total_spent_since_first_action,
                dps=visitor.security_performance.dps,
                dps_since_first_action=visitor.security_performance.dps_since_first_action,
                investment_yield=visitor.security_performance.investment_yield,
                investment_yield_since_first_action=visitor.security_performance.investment_yield_since_first_action,
                _close_price=close_price,
                _yesterday_price=yesterday_price,
            )
            trend.append(
                {
                    'action': action,
                    'performance': performance,
                    'volume_change': volume_change,
                    'datetime': action.datetime,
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

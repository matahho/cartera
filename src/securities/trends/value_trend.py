import copy

from dateutil.rrule import rrule, DAILY
from django.conf import settings

from securities.models import SecurityChange, Security
from securities.price_v2 import Price
from securities.security_performance import SecurityPerformance


class SecurityValueTrend:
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

    def get_trend(self) -> list[SecurityPerformance]:
        if self._trend is not None:
            return self._trend

        actions = self._generate_and_get_actions()
        if not actions:
            return []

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

        (
            actions_before_first_day,
            actions_since_first_day_by_date_map,
        ) = self._organize_actions_for_calculation(actions)

        security_changes = self._generate_and_get_security_changes()

        (
            tradable_volume,
            non_tradable_volume,
            security_changes_since_first_day_by_date_map,
        ) = self._organize_security_changes_for_calculation(security_changes)

        visitor = self.performance_strategy.get_performance_visitor()

        for action in actions_before_first_day:
            action.accept(visitor)

        trend = []
        for date_time in rrule(
            DAILY, dtstart=self.start_datetime, until=self.end_datetime
        ):
            date = date_time.date()
            actions_in_this_date = actions_since_first_day_by_date_map.get(date, [])
            security_changes_in_this_date = (
                security_changes_since_first_day_by_date_map.get(date, [])
            )

            for action in actions_in_this_date:
                action.accept(visitor)
            for security_change in security_changes_in_this_date:
                if security_change.is_tradable:
                    tradable_volume += security_change.volume_change
                else:
                    non_tradable_volume += security_change.volume_change

            close_price = int(
                close_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )
            yesterday_price = int(
                yesterday_price_dict.get(date.strftime(settings.DATE_STR_FORMAT))
                or Security.SECURITY_NOMINAL_PRICE
            )
            performance = copy.deepcopy(visitor.security_performance)
            performance._close_price = close_price
            performance._yesterday_price = yesterday_price
            performance.target_datetime = date_time
            trend.append(performance)

        self._trend = trend
        return self._trend

    def _organize_actions_for_calculation(self, actions):
        actions_before_first_day = []
        actions_by_date_map = dict()
        for action in actions:
            date = action.datetime.date()
            if action.datetime < self.start_datetime:
                actions_before_first_day.append(action)
            else:
                if date not in actions_by_date_map:
                    actions_by_date_map[date] = []
                actions_by_date_map[date].append(action)
        return actions_before_first_day, actions_by_date_map

    def _organize_security_changes_for_calculation(self, security_changes):
        first_security_change_after_start_index = 0
        tradable_volume = 0
        non_tradable_volume = 0
        security_change_by_date_map = dict()

        for first_security_change_after_start_index in range(len(security_changes)):
            item = security_changes[first_security_change_after_start_index]
            if item.datetime >= self.start_datetime:
                break
            if item.is_tradable:
                tradable_volume += item.volume_change
            else:
                non_tradable_volume += item.volume_change

        if first_security_change_after_start_index < len(security_changes):
            for item in security_changes[first_security_change_after_start_index:]:
                date = item.datetime.date()
                if date not in security_change_by_date_map:
                    security_change_by_date_map[date] = []
                security_change_by_date_map[date].append(item)

        return tradable_volume, non_tradable_volume, security_change_by_date_map

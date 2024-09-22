from itertools import chain
from operator import attrgetter
from actions.capital_raise.models import CapitalRaise
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.visitors.stock_right_performance import (
    StockRightPerformanceActionVisitor,
)


class StockRightStrategy(BaseSecurityPerformanceStrategy):
    def get_queryset_from_db(self, last_opened_position_datetime):
        if not last_opened_position_datetime:
            return []
        common_actions = super().get_queryset_from_db(last_opened_position_datetime)
        capital_raise_queryset = CapitalRaise.objects.filter(
            datetime__gte=last_opened_position_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            datetime__gte=last_opened_position_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_dismissals_queryset = StockRightDismissal.objects.filter(
            datetime__gte=last_opened_position_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )

        actions = sorted(
            chain(
                common_actions,
                capital_raise_queryset,
                stock_right_usage_queryset,
                stock_right_dismissals_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    def _initialize_performance_visitor(self):
        return StockRightPerformanceActionVisitor()

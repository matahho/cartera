from itertools import chain
from operator import attrgetter
from actions.capital_raise.models import CapitalRaise
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.visitors.stock_right_performance import (
    StockRightPerformanceActionVisitor,
)


class StockRightStrategy(BaseSecurityPerformanceStrategy):
    query_util = StockRightQueryUtils

    def _get_queryset_from_db_with_kwargs(self, start_datetime):
        if not start_datetime:
            return []
        common_actions = super().get_queryset_from_db(start_datetime)
        capital_raise_queryset = CapitalRaise.objects.filter(
            datetime__gte=start_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            datetime__gte=start_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_dismissals_queryset = StockRightDismissal.objects.filter(
            datetime__gte=start_datetime,
            stock_right_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        denied_stock_right_usages_queryset = DeniedStockRightUsage.objects.filter(
            datetime__gte=start_datetime,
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
                denied_stock_right_usages_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    def _initialize_performance_visitor(self):
        return StockRightPerformanceActionVisitor(self.filter_kwargs)

    def _get_security_attr_from_action(self, action):
        try:
            return StockRightQueryUtils.get_related_security_of_action(action)
        except InvalidActionTypeForTargetSecurity:
            return None

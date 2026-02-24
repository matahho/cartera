from itertools import chain
from operator import attrgetter

from actions.capital_raise.models import CapitalRaise
from actions.option_settlements.models import OptionSettlement
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.query_utils.stock_query_utils import (
    StockQueryUtils,
)
from securities.visitors import StockPerformanceActionVisitor


class StockStrategy(BaseSecurityPerformanceStrategy):
    query_util = StockQueryUtils
    visitor_class = StockPerformanceActionVisitor

    def _get_queryset_from_db_with_kwargs(
        self,
    ):
        common_actions = super().get_queryset_from_db()
        capital_raise_queryset = CapitalRaise.objects.filter(
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            original_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        option_settlement_queryset = OptionSettlement.objects.filter(
            underlying_asset=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        underwrite_queryset = UnderwriteConversion.objects.filter(
            underlying_asset=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )

        actions = sorted(
            chain(
                common_actions,
                capital_raise_queryset,
                stock_right_usage_queryset,
                option_settlement_queryset,
                underwrite_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

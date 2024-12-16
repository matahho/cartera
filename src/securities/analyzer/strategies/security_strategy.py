from itertools import chain
from operator import attrgetter
from actions.capital_raise.models import CapitalRaise
from actions.option_settlements.models import OptionSettlement
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.visitors import SecurityPerformanceActionVisitor


class SecurityStrategy(BaseSecurityPerformanceStrategy):
    def get_queryset_from_db(self, start_datetime):
        if not start_datetime:
            return []
        common_actions = super().get_queryset_from_db(start_datetime)
        capital_raise_queryset = CapitalRaise.objects.filter(
            datetime__gte=start_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            datetime__gte=start_datetime,
            original_security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        option_settlement_queryset = OptionSettlement.objects.filter(
            datetime__gte=start_datetime,
            underlying_asset=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        underwrite_queryset = UnderwriteConversion.objects.filter(
            datetime__gte=start_datetime,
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

    def _initialize_performance_visitor(self):
        return SecurityPerformanceActionVisitor(filter_kwargs=self.filter_kwargs)

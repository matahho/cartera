from itertools import chain
from operator import attrgetter

from actions.option_settlements.models import OptionSettlement
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.visitors import OptionPerformanceActionVisitor


class OptionStrategy(BaseSecurityPerformanceStrategy):
    def get_queryset_from_db(self, last_opened_position_datetime):
        if not last_opened_position_datetime:
            return []

        common_actions = super().get_queryset_from_db(last_opened_position_datetime)
        option_settlement_queryset = OptionSettlement.objects.filter(
            datetime__gte=last_opened_position_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        actions = sorted(
            chain(
                common_actions,
                option_settlement_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    def _initialize_performance_visitor(self):
        return OptionPerformanceActionVisitor()

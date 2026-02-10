from itertools import chain
from operator import attrgetter

from actions.option_settlements.models import OptionSettlement
from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.visitors import OptionPerformanceActionVisitor


class OptionStrategy(BaseSecurityPerformanceStrategy):
    def get_queryset_from_db(self, start_datetime):
        if not start_datetime:
            return []

        common_actions = super().get_queryset_from_db(start_datetime)
        option_settlement_queryset = OptionSettlement.objects.filter(
            datetime__gte=start_datetime,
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
        return OptionPerformanceActionVisitor(filter_kwargs=self.filter_kwargs)

    def _get_security_attr_from_action(self, action):
        try:
            return OptionQueryUtils.get_security_attr_of_action(action)
        except InvalidActionTypeForTargetSecurity:
            return None

from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.visitors import OptionPerformanceActionVisitor


class OptionStrategy(BaseSecurityPerformanceStrategy):
    query_util = OptionQueryUtils

    def _initialize_performance_visitor(self):
        return OptionPerformanceActionVisitor(filter_kwargs=self.filter_kwargs)

    def _get_security_attr_from_action(self, action):
        try:
            return OptionQueryUtils.get_security_attr_of_action(action)
        except InvalidActionTypeForTargetSecurity:
            return None

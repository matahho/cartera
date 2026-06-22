from securities.analyzer.strategies.base import BaseSecurityPerformanceStrategy
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.visitors import OptionPerformanceActionVisitor


class OptionStrategy(BaseSecurityPerformanceStrategy):
    query_util = OptionQueryUtils
    visitor_class = OptionPerformanceActionVisitor

from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.reports.ptd_trades.creators.base import BasePTDTradeEntryCreator
from securities.visitors import OptionPerformanceActionVisitor


class OptionPTDTradeEntryCreator(BasePTDTradeEntryCreator):
    QUERY_UTIL_CLASS = OptionQueryUtils
    ACTION_VISITOR_CLASS = OptionPerformanceActionVisitor

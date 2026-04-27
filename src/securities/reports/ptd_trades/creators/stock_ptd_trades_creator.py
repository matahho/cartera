from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.reports.ptd_trades.creators.base import BasePTDTradeEntryCreator
from securities.visitors import (
    StockPerformanceActionVisitor,
)


class StockPTDTradeEntryCreator(BasePTDTradeEntryCreator):
    QUERY_UTIL_CLASS = StockQueryUtils
    ACTION_VISITOR_CLASS = StockPerformanceActionVisitor

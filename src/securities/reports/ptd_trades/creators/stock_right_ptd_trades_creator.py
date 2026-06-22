from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.reports.ptd_trades.creators.base import BasePTDTradeEntryCreator
from securities.visitors import (
    StockRightPerformanceActionVisitor,
)


class StockRightPTDTradeEntryCreator(BasePTDTradeEntryCreator):
    QUERY_UTIL_CLASS = StockRightQueryUtils
    ACTION_VISITOR_CLASS = StockRightPerformanceActionVisitor

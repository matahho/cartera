import logging

from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.reports.kardex.enrichers.base import BaseKardexEntryEnricher
from securities.visitors import (
    StockRightPerformanceActionVisitor,
)

logger = logging.getLogger('django')


class StockRightKardexEntryEnricher(BaseKardexEntryEnricher):
    QUERY_UTIL_CLASS = StockRightQueryUtils
    ACTION_VISITOR_CLASS = StockRightPerformanceActionVisitor

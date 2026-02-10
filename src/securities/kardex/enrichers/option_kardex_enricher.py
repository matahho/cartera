import logging

from securities.query_utils.options_query_utils import (
    OptionQueryUtils,
)
from securities.kardex.enrichers.base import BaseKardexEntryEnricher
from securities.visitors import (
    OptionPerformanceActionVisitor,
)

logger = logging.getLogger('django')


class OptionKardexEntryEnricher(BaseKardexEntryEnricher):
    QUERY_UTIL_CLASS = OptionQueryUtils
    ACTION_VISITOR_CLASS = OptionPerformanceActionVisitor

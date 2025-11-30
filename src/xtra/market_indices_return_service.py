from xtra.market_data_cache_service import (
    MarketIndicesCacheService,
    AllMarketIndicesData,
)
from xtra.base_market_data_return_service import BaseMarketDataReturnService
from dataclasses import dataclass
from typing import Optional
from xtra.base_cache_service import BaseMarketData


@dataclass
class AllMarketIndicesReturnData(BaseMarketData):
    # This class' fields should be exact same fields as AllMarketIndicesData with a _return postfix.
    overall_index_return: Optional[float] = None
    equal_weighted_index_return: Optional[float] = None
    free_float_indicator_return: Optional[float] = None
    no_duplicate_indicator_return: Optional[float] = None
    enigma_indicator_return: Optional[float] = None


class MarketIndicesReturnService(BaseMarketDataReturnService):
    cache_service = MarketIndicesCacheService
    data_class = AllMarketIndicesData
    return_data_class = AllMarketIndicesReturnData

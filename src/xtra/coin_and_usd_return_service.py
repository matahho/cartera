from xtra.base_market_data_return_service import BaseMarketDataReturnService
from xtra.coin_and_usd_cache_service import CoinAndUSDCacheService, CoinAndUSDData
from dataclasses import dataclass
from xtra.base_cache_service import BaseMarketData
from typing import Optional


@dataclass
class CoinAndUSDReturnData(BaseMarketData):
    # This class' fields should be exact same fields as CoinAndUSDData with a _return postfix.
    free_usd_return: Optional[int] = None
    nima_usd_return: Optional[int] = None
    bahar_azadi_coin_return: Optional[int] = None


class CoinAndUSDReturnService(BaseMarketDataReturnService):
    cache_service = CoinAndUSDCacheService
    data_class = CoinAndUSDData
    return_data_class = CoinAndUSDReturnData

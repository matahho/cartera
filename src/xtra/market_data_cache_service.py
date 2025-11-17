import datetime
import requests
from django.conf import settings
from requests import HTTPError
from logging import getLogger
from dataclasses import dataclass
from typing import Optional
from xtra.base_cache_service import (
    BaseMarketData,
    BaseMarketDataCacheService,
    BaseMarketDataPopulator,
)


logger = getLogger('django')


@dataclass
class AllMarketIndicesData(BaseMarketData):
    overall_index: Optional[float] = None
    equal_weighted_index: Optional[float] = None
    free_float_indicator: Optional[float] = None
    no_duplicate_indicator: Optional[float] = None
    enigma_indicator: Optional[float] = None


class MarketIndicesCacheService(BaseMarketDataCacheService):
    cache_key_prefix = 'full_market_indices_cache'
    data_class = AllMarketIndicesData


class MarketIndicesDataPopulator(BaseMarketDataPopulator):
    cache_service = MarketIndicesCacheService
    data_class = AllMarketIndicesData

    def _get_data_from_api(
        self, from_date: datetime.date = None, to_date: datetime.date = None
    ):
        url = f'{settings.PRESTO_BASE_URL}/api/v1/{settings.PRESTO_MARKET_INDICES_PATH}'
        response = requests.get(url)
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
        response_data = response.json()
        return response_data

    def _get_mapped_data_from_api_response(self, api_response_data: list) -> dict:
        data_dict = dict()
        for item in api_response_data:
            date = datetime.date.fromisoformat(item['report_date'])
            full_market_data_obj = self.data_class(
                date=date,
                overall_index=item.get('overall_index'),
                equal_weighted_index=item.get('equal_weighted_index'),
                free_float_indicator=item.get('free_float_indicator'),
                no_duplicate_indicator=item.get('no_duplicate_indicator'),
                enigma_indicator=item.get('enigma_indicator'),
            )
            data_dict[date] = full_market_data_obj

        return data_dict

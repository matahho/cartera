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
class CoinAndUSDData(BaseMarketData):
    free_usd: Optional[int] = None
    nima_usd: Optional[int] = None
    bahar_azadi_coin: Optional[int] = None


class CoinAndUSDCacheService(BaseMarketDataCacheService):
    cache_key_prefix = 'coin_and_usd_cache'
    data_class = CoinAndUSDData


class CoinAndUSDDataPopulator(BaseMarketDataPopulator):
    cache_service = CoinAndUSDCacheService
    data_class = CoinAndUSDData

    def _get_data_from_api(
        self, from_date: datetime.date = None, to_date: datetime.date = None
    ):
        url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_COIN_AND_CURRENCY_PATH}'
        params = dict()
        if from_date:
            params['from'] = from_date.isoformat()
        if to_date:
            params['to'] = to_date.isoformat()

        headers = {'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
        response = requests.get(
            url,
            headers=headers,
            params=params,
        )
        try:
            response.raise_for_status()
        except HTTPError as e:
            logger.error(e)
            raise HTTPError(str(e) + ' - ' + e.response.text, response=response)

        return response.json()['data']

    def _get_mapped_data_from_api_response(self, api_response_data: list) -> dict:
        mapped_data = dict()
        for item in api_response_data:
            date = datetime.date.fromisoformat(item['report_date'])
            coin_and_usd_data_obj = self.data_class(
                date=date,
                free_usd=item.get('free_dollar'),
                nima_usd=item.get('nima_dollar'),
                bahar_azadi_coin=item.get('bahar_azadi_coin'),
            )
            mapped_data[date] = coin_and_usd_data_obj
        return mapped_data

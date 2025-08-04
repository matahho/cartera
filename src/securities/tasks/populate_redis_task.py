import datetime
import logging

import requests
from django.conf import settings
from requests import HTTPError

from core.celery_config import app
from securities.models import Security
from securities.price_v2 import Price
from securities.utils import get_all_price_history_a_security_from_core
from securities.utils import get_market_data_of_securities_for_a_date_from_core

logger = logging.getLogger('django')


@app.task(
    name='populate_daily_prices',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=20 * 60,
)
def populate_daily_prices_task():
    securities = Security.objects.all()
    total = securities.count()
    progress = 1
    for security in securities:
        url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/securities/{security.enigma_id}/market_data_history/'
        response = requests.get(
            url,
            headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        )
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
        response_data = response.json()['data'].get('results', [])
        price = Price()
        for price_data in response_data:
            price.set_cache_close_price_of_a_security_for_a_date(
                security_enigma_id=security.enigma_id,
                date=price_data['report_date'],
                close_price=price_data['close_price'],
            )
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security_enigma_id=security.enigma_id,
                date=price_data['report_date'],
                yesterday_price=price_data['yesterday_price'],
            )

        logger.info(f'Cached price of {progress} from total of {total} securities')
        progress += 1


@app.task(
    name='populate_price_of_a_security',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def populate_price_of_a_security_task(security_id):
    security = Security.objects.get(id=security_id)

    price_data = get_all_price_history_a_security_from_core(security)
    price = Price()
    for item in price_data:
        date = datetime.datetime.strptime(item['date'], settings.DATE_STR_FORMAT).date()
        if item['close_price']:
            price.set_cache_close_price_of_a_security_for_a_date(
                security_enigma_id=security.enigma_id,
                date=date,
                close_price=item['close_price'],
            )
        if item['yesterday_price']:
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security_enigma_id=security.enigma_id,
                date=date,
                yesterday_price=item['yesterday_price'],
            )


@app.task(
    name='populate_redis_price_for_a_date',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def populate_redis_price_for_a_date_task(date_str):
    securities = list(Security.objects.all())
    date = datetime.datetime.strptime(date_str, settings.DATE_STR_FORMAT).date()
    chunk_size = 1000
    price = Price()
    for i in range(0, len(securities), chunk_size):
        chunk_end = i + chunk_size
        security_chunk = securities[i:chunk_end]
        security_md_dict = get_market_data_of_securities_for_a_date_from_core(
            security_chunk, date
        )
        for security_enigma_id, md in security_md_dict.items():
            price.set_cache_close_price_of_a_security_for_a_date(
                security_enigma_id=security_enigma_id,
                date=date,
                close_price=md['close_price'],
            )
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security_enigma_id=security_enigma_id,
                date=date,
                yesterday_price=md['yesterday_price'],
            )
        logger.info(
            f'Cached price of {chunk_end} from total of {len(securities)} securities'
        )

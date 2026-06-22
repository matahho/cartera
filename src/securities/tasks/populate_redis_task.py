import datetime
import logging

import requests
from dateutil.rrule import DAILY, rrule
from django.conf import settings
from django.utils import timezone
from requests import HTTPError

from core.celery_config import app
from securities.models import Security
from securities.models.security import SecurityTypeChoices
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
    date_close_price_mapping = {
        datetime.date.fromisoformat(item['date']): item['close_price']
        for item in price_data
    }
    date_yesterday_price_mapping = {
        datetime.date.fromisoformat(item['date']): item['yesterday_price']
        for item in price_data
    }
    price.set_cache_close_price_for_multiple_days_of_a_security(
        security.enigma_id, date_close_price_mapping
    )
    price.set_cache_yesterday_price_for_multiple_days_of_a_security(
        security.enigma_id, date_yesterday_price_mapping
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
        close_price_map = {
            security_enigma_id: md['close_price']
            for security_enigma_id, md in security_md_dict.items()
        }
        yesterday_price_map = {
            security_enigma_id: md['yesterday_price']
            for security_enigma_id, md in security_md_dict.items()
        }
        price.set_cache_close_price_of_multiple_securities_for_a_date(
            date=date, security_price_mapping=close_price_map
        )
        price.set_cache_yesterday_price_for_multiple_securities_for_a_date(
            date=date, security_yesterday_price_mapping=yesterday_price_map
        )
        logger.info(
            f'Cached price of {chunk_end} from total of {len(securities)} securities'
        )


@app.task(
    name='populate_last_ten_days_price_of_out_of_exchange_funds',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def populate_last_ten_days_price_of_out_of_exchange_funds():
    securities = list(
        Security.objects.filter(security_type=SecurityTypeChoices.OUT_OF_EXCHANGE_FUND)
    )
    today = timezone.now().date()
    price = Price()
    for datetime_obj in rrule(
        DAILY, dtstart=today - datetime.timedelta(days=10), until=today
    ):
        cur_date = datetime_obj.date()
        security_md_dict = get_market_data_of_securities_for_a_date_from_core(
            securities, cur_date
        )
        close_price_map = {
            security_enigma_id: md['close_price']
            for security_enigma_id, md in security_md_dict.items()
        }
        yesterday_price_map = {
            security_enigma_id: md['yesterday_price']
            for security_enigma_id, md in security_md_dict.items()
        }
        price.set_cache_close_price_of_multiple_securities_for_a_date(
            date=cur_date, security_price_mapping=close_price_map
        )
        price.set_cache_yesterday_price_for_multiple_securities_for_a_date(
            date=cur_date, security_yesterday_price_mapping=yesterday_price_map
        )
        logger.info(f'Cached price of funds for {cur_date.isoformat()}')

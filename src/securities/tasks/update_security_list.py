import datetime
import logging

import requests
from django.conf import settings
from django.utils import timezone
from requests import HTTPError

from core.celery_config import app
from securities.exceptions import (
    InvalidSecurityTypeError,
    MissingYesterdayPriceError,
)
from securities.models.security import SecurityTypeChoices, Security
from securities.price_v2 import Price

logger = logging.getLogger('django')


def _extract_security_data(security_from_response):
    industry = security_from_response.get('industry')
    if industry:
        industry_code = str(industry.get('industry_code'))
    else:
        industry_code = None

    if 'yesterday_price' not in security_from_response:
        raise MissingYesterdayPriceError(
            f"'yesterday_price' key is missing for security {security_from_response.get('id')}"
        )

    return {
        'enigma_id': security_from_response.get('id'),
        'name': security_from_response.get('name'),
        'symbol': security_from_response.get('symbol'),
        'industry_code': industry_code,
        'live_last_price': security_from_response.get('latest_last_price'),
        'live_close_price': security_from_response.get('latest_close_price'),
        'yesterday_price': security_from_response.get('yesterday_price'),
        'security_type': _map_core_security_type_to_cartera(
            (security_from_response.get('security_type'))
        ),
        'symbol_12chars': security_from_response.get('symbol_12chars'),
    }


@app.task(
    name='update_security_list_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_security_list_task():
    all_securities = fetch_security_list_from_core()
    target_date = timezone.now().date()
    _update_security_and_price(all_securities, target_date)


def fetch_security_list_from_core(date=None):
    url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_SECURITY_LIST_PATH}'
    if date:
        url += f'?target_date={date}'
    response = requests.get(
        url, headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
    )
    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    all_securities = response.json().get('data')

    return all_securities


def _map_core_security_type_to_cartera(security_type_number):
    try:
        security_type_map = {
            1: SecurityTypeChoices.STOCK,
            2: SecurityTypeChoices.OUT_OF_EXCHANGE_STOCK,
            3: SecurityTypeChoices.BOND,
            4: SecurityTypeChoices.OPTION,
            5: SecurityTypeChoices.FUND,
            6: SecurityTypeChoices.FUTURE,
            7: SecurityTypeChoices.COMMODITY,
            8: SecurityTypeChoices.LOAN,
            9: SecurityTypeChoices.INTANGIBLE,
            10: SecurityTypeChoices.STOCK_RIGHT,
            11: SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
            12: SecurityTypeChoices.INSURER_OPTION,
        }
        return security_type_map[security_type_number]
    except KeyError as e:
        raise InvalidSecurityTypeError from e


@app.task(
    name='update_all_securities_price_for_a_date',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_all_securities_price_for_a_date(date_str):

    date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    all_securities = fetch_security_list_from_core(date)
    target_date = date
    _update_security_and_price(all_securities, target_date)


def _update_security_and_price(securities_from_response, target_date):
    securities_data = [
        _extract_security_data(security_from_response)
        for security_from_response in securities_from_response
    ]
    security_objects = []
    for item in securities_data:
        unwanted_keys = ['live_last_price', 'live_close_price', 'yesterday_price']
        security_objects.append(
            Security(
                **{key: item[key] for key in item.keys() if key not in unwanted_keys}
            )
        )
    Security.objects.bulk_create(
        security_objects,
        update_conflicts=True,
        unique_fields=[
            'enigma_id',
        ],
        update_fields=[
            'name',
            'symbol',
            'industry_code',
            'security_type',
            'symbol_12chars',
        ],
    )
    price = Price()
    close_price_mapping = {}
    yesterday_price_mapping = {}
    for security_data in securities_data:
        if security_data['security_type'] != SecurityTypeChoices.OUT_OF_EXCHANGE_FUND:
            if security_data['live_close_price'] is not None:
                close_price_mapping[security_data['enigma_id']] = security_data[
                    'live_close_price'
                ]
            if security_data['yesterday_price'] is not None:
                yesterday_price_mapping[security_data['enigma_id']] = security_data[
                    'yesterday_price'
                ]
    if close_price_mapping:
        price.set_cache_close_price_of_multiple_securities_for_a_date(
            date=target_date, security_price_mapping=close_price_mapping
        )
    if yesterday_price_mapping:
        price.set_cache_yesterday_price_for_multiple_securities_for_a_date(
            date=target_date, security_yesterday_price_mapping=yesterday_price_mapping
        )

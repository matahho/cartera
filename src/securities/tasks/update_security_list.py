import datetime
import logging

import requests
from django.conf import settings
from django.utils import timezone

from core.celery_config import app
from securities import price
from securities.exceptions import InvalidIndustryException
from securities.models import Security
from securities.models.industry_choices import INDUSTRY_CHOICE
from securities.models.option_details import OptionTypeChoices, OptionDetail
from securities.models.security import SecurityTypeChoices

logger = logging.getLogger('django')


@app.task(
    name='update_security_list_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_security_list_task():
    def _extract_security_data(security_from_response):
        industry = security_from_response.get('industry')
        industry_choices = [choice[0] for choice in INDUSTRY_CHOICE]
        if industry:
            industry_code = str(industry.get('industry_code'))
            if industry_code not in industry_choices:
                raise InvalidIndustryException(
                    f'Invalid Industry choice for security: {industry_code} given for '
                    f'security {security_from_response.get("id")}'
                )
        else:
            industry_code = None

        return {
            'enigma_id': security_from_response.get('id'),
            'name': security_from_response.get('name'),
            'symbol': security_from_response.get('symbol'),
            'industry_code': industry_code,
            'live_last_price': security_from_response.get('latest_last_price'),
            'live_close_price': security_from_response.get('latest_close_price'),
            'yesterday_price': security_from_response.get('yesterday_price'),
            # 'security_type': _map_core_security_type_to_cartera(
            #     (security_from_response.get('security_type'))
            # ),
        }

    all_securities = fetch_security_list_from_core()
    securities_data = [
        _extract_security_data(security_from_response)
        for security_from_response in all_securities
    ]
    security_objects = []
    for item in securities_data:
        security_objects.append(
            Security(
                **{key: item[key] for key in item.keys() if key != 'yesterday_price'}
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
            'live_last_price',
            'live_close_price',
            # 'security_type',
            # TODO revert this
        ],
    )
    for security_data in securities_data:
        if security_data['live_close_price'] is not None:
            price.set_cache_close_price_of_a_security_for_a_date(
                security_data['enigma_id'],
                timezone.now().date().strftime(settings.DATE_STR_FORMAT),
                security_data['live_close_price'],
            )
        if security_data['yesterday_price'] is not None:
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security_data['enigma_id'],
                timezone.now().date().strftime(settings.DATE_STR_FORMAT),
                security_data['yesterday_price'],
            )
    _add_some_options()


def fetch_security_list_from_core():
    page = 1
    has_next_page = True
    all_securities = []
    while has_next_page:
        url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_SECURITY_LIST_PATH}/?page={page}'
        response = requests.get(
            url, headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
        )
        response.raise_for_status()
        response_data = response.json().get('data')
        all_securities.extend(response_data.get('results'))
        has_next_page = response_data.get('next')
        page += 1

    return all_securities


def _map_core_security_type_to_cartera(security_type_number):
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


def _add_some_options():
    try:
        underlying_asset = Security.objects.filter(symbol='فولاد').first()
        CHOSEN_SECURITIES = {
            # CALLS
            'ستران': {
                'option_type': OptionTypeChoices.CALL,
                'strike_price': 3_500,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سفارس': {
                'option_type': OptionTypeChoices.CALL,
                'strike_price': 3_750,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سیدکو': {
                'option_type': OptionTypeChoices.CALL,
                'strike_price': 4_000,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سیتا': {
                'option_type': OptionTypeChoices.CALL,
                'strike_price': 4_500,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            # PUTS
            'سپاها': {
                'option_type': OptionTypeChoices.PUT,
                'strike_price': 3_500,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سجام': {
                'option_type': OptionTypeChoices.PUT,
                'strike_price': 3_750,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سشرق': {
                'option_type': OptionTypeChoices.PUT,
                'strike_price': 4_000,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
            'سرود': {
                'option_type': OptionTypeChoices.PUT,
                'strike_price': 4_500,
                'expiration_date': datetime.date(2024, 8, 21),
                'underlying_asset': underlying_asset,
            },
        }
        for symbol, option_detail in CHOSEN_SECURITIES.items():
            option = Security.objects.get(symbol=symbol)
            option.security_type = SecurityTypeChoices.OPTION
            option.save(update_fields=['security_type'])
            OptionDetail.objects.get_or_create(
                security=option,
                defaults={
                    'underlying_asset': underlying_asset,
                    'contract_size': 1000,
                    'expiration_date': option_detail['expiration_date'],
                    'strike_price': option_detail['strike_price'],
                    'option_type': option_detail['option_type'],
                },
            )
    except Exception as e:
        logger.exception(e)

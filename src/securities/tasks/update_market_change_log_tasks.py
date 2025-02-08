import logging

import requests
from django.conf import settings
from requests import HTTPError

from core.celery_config import app
from securities.models import Security
from securities.models.market_change_log import SecurityMarketChangeLog, MarketChoice

logger = logging.getLogger('django')


@app.task(
    name='update_market_change_log_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_market_change_log_task():
    def _extract_market_change_log_data(market_change_log_from_response):
        return {
            'active_market': _map_market_id_to_market_choice(
                market_change_log_from_response['active_market_id']
            ),
            'security_enigma_id': market_change_log_from_response['security_id'],
            'date': market_change_log_from_response['date'],
        }

    all_change_logs = _fetch_market_change_logs_from_core()
    market_change_logs_data = [
        _extract_market_change_log_data(change_log_data)
        for change_log_data in all_change_logs
    ]
    security_enigma_ids = set(
        [item['security_enigma_id'] for item in market_change_logs_data]
    )
    securities = Security.objects.filter(enigma_id__in=security_enigma_ids)
    securities_in_cartera = {security.enigma_id: security for security in securities}
    market_change_log_objs = []
    for item in market_change_logs_data:
        security_enigma_id = item.pop('security_enigma_id')
        if security_enigma_id in securities_in_cartera:
            item['security_id'] = securities_in_cartera[security_enigma_id].id
            market_change_log_objs.append(SecurityMarketChangeLog(**item))
    SecurityMarketChangeLog.objects.bulk_create(
        market_change_log_objs,
        update_conflicts=True,
        unique_fields=['security_id', 'date'],
        update_fields=['active_market'],
    )


def _get_single_page_of_market_change_logs(page_num):
    url = (
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
        f'{settings.ENIGMA_CORE_MARKET_CHANGE_LOG_PATH}/?page={page_num}&page_size=500'
    )
    response = requests.get(
        url, headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
    )
    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    return response.json()


def _fetch_market_change_logs_from_core():
    page = 1
    has_next_page = True
    all_change_logs = []
    while has_next_page:
        response = _get_single_page_of_market_change_logs(page)
        response_data = response.get('data')
        all_change_logs.extend(response_data.get('results'))
        has_next_page = response_data.get('next')
        page += 1

    return all_change_logs


def _map_market_id_to_market_choice(market_enigma_id):
    market_enigma_id_map = {
        32: MarketChoice.BOURSE,
        31: MarketChoice.FARA_BOURSE,
        29: MarketChoice.FARA_BOURSE,  # Fara Bourse basic
        28: MarketChoice.FARA_BOURSE,  # Fara Bourse basic
        30: MarketChoice.DERIVATIVE,
        27: MarketChoice.ENERGY,
        24: MarketChoice.COMMODITY,
    }
    return market_enigma_id_map[int(market_enigma_id)]

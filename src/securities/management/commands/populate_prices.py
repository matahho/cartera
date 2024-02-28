import logging

import requests
from django.conf import settings
from django.core.management import BaseCommand

from core.redis import redis_db
from securities.models import Security

logger = logging.getLogger('django')


def populate_all_prices():
    securities = Security.objects.all()
    total = securities.count()
    progress = 1
    for security in securities:
        add_all_prices_of_a_security_to_cache(security)
        logger.info(f'Cached price of {progress} from total of {total} securities')
        progress += 1


def add_all_prices_of_a_security_to_cache(security):
    url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/securities/{security.enigma_id}/market-data-history/'
    has_next = True
    page = 1
    while has_next:
        response = requests.get(
            url + f'?page={page}',
            headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        )
        response.raise_for_status()
        response = response.json()
        response_data = response['data'].get('results', [])
        for price_data in response_data:
            redis_db.hset(
                security.enigma_id, price_data['report_date'], price_data['close_price']
            )
        page += 1
        has_next = response['data']['next']


class Command(BaseCommand):
    help = 'Example Usage: python manage.py populate_prices'

    def handle(self, *args, **options):
        populate_all_prices()

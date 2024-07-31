import logging

from django.core.management import BaseCommand

from securities import price
from securities.models import Security
from securities.utils import get_all_price_history_a_security_from_core

logger = logging.getLogger('django')


def populate_price_of_a_security(security_id):
    security = Security.objects.get(id=security_id)

    response = get_all_price_history_a_security_from_core(security)
    price_data = response[security.enigma_id]
    for item in price_data:
        if price_data['close_price']:
            price.set_cache_close_price_of_a_security_for_a_date(
                security.enigma_id, item['date'], item['close_price']
            )
        if price_data['yesterday_price']:
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security.enigma_id,
                item['date'],
                item['yesterday_price'],
            )


class Command(BaseCommand):
    help = 'Example Usage: python manage.py populate_prices {START_DATE}'

    def handle(self, *args, **options):
        if args:
            security_id = args[0]

            populate_price_of_a_security(security_id)
        else:
            logger.warning('Provide security id')

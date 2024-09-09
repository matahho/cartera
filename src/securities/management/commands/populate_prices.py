import logging

from django.conf import settings
from django.core.management import BaseCommand

from core.celery_config import app
from securities import price
from securities.models import Security
from securities.utils import get_all_price_history_a_security_from_core

logger = logging.getLogger('django')


@app.task(
    name='update_price_of_a_security',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=3 * 60,
)
def populate_price_of_a_security(security_id):
    security = Security.objects.get(id=security_id)

    price_data = get_all_price_history_a_security_from_core(security)
    for item in price_data:
        if item['close_price']:
            price.set_cache_close_price_of_a_security_for_a_date(
                security.enigma_id, item['date'], item['close_price']
            )
        if item['yesterday_price']:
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

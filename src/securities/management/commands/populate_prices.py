import datetime
import logging

from dateutil.rrule import rrule, DAILY
from django.conf import settings
from django.core.management import BaseCommand
from django.utils import timezone

from securities import price
from securities.models import Security
from securities.utils import get_market_data_of_securities_for_a_date_from_core

logger = logging.getLogger('django')


def populate_price_of_a_security(security_id, start_date):
    security = Security.objects.get(id=security_id)
    end_date = timezone.now().date()
    for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
        response = get_market_data_of_securities_for_a_date_from_core(
            [security], date_time.date()
        )
        date_str = date_time.strftime(settings.DATE_STR_FORMAT)
        price_data = response[security.enigma_id]
        price.set_cache_close_price_of_a_security_for_a_date(
            security.enigma_id, date_str, price_data['close_price']
        )
        price.set_cache_yesterday_price_of_a_security_for_a_date(
            security.enigma_id,
            date_str,
            price_data['yesterday_price'],
        )


class Command(BaseCommand):
    help = 'Example Usage: python manage.py populate_prices {SECURITY_ID} {START_DATE}'

    def handle(self, *args, **options):
        if args:
            security_id = args[0]
            start_date_str = args[1]
            start_date = datetime.datetime.strptime(
                start_date_str, settings.DATE_STR_FORMAT
            )
            populate_price_of_a_security(security_id, start_date)
        print('Provide security_id and start date')

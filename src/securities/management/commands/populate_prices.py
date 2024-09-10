import logging

from django.core.management import BaseCommand

from securities.tasks.populate_redis_task import populate_price_of_a_security_task

logger = logging.getLogger('django')


class Command(BaseCommand):
    help = 'Example Usage: python manage.py populate_prices {START_DATE}'

    def handle(self, *args, **options):
        if args:
            security_id = args[0]

            populate_price_of_a_security_task(security_id)
        else:
            logger.warning('Provide security id')

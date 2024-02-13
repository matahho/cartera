from django.core.management import BaseCommand

from actions.dps.consumers import consume_dividends


class Command(BaseCommand):
    help = 'Example Usage: python manage.py consume_dps'

    def handle(self, *args, **options):
        consume_dividends()

from django.core.management import BaseCommand

from actions.capital_raise.consumers import consume_capital_raises


class Command(BaseCommand):
    help = 'Example Usage: python manage.py consume_capital_raise'

    def handle(self, *args, **options):
        consume_capital_raises()

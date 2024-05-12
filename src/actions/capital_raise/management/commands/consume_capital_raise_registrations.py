from django.core.management import BaseCommand

from actions.capital_raise.consumers import consume_capital_raise_registrations


class Command(BaseCommand):
    help = 'Example Usage: python manage.py consume_capital_raise_registrations'

    def handle(self, *args, **options):
        consume_capital_raise_registrations()

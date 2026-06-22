from django.conf import settings

from accounting import __version__
from accounting.settings import DJANGO_LEDGER_THEME


def django_ledger_context(request):
    return {
        'DEBUG': settings.DEBUG,
        'VERSION': __version__,
        'DJANGO_LEDGER_THEME': DJANGO_LEDGER_THEME,
    }

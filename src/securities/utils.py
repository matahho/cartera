from django.conf import settings


def get_prices_cache_key(symbol_12chars):
    return f'{settings.PRICE_REDIS_KEY}_{symbol_12chars}'

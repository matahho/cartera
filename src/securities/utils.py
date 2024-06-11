import requests
from django.conf import settings
from django.db import models

from securities.exceptions import (
    NotStockRightSecurityError,
    OriginalSecurityDoesNotExistsError,
    InvalidSecurityIDError,
)
from securities.models import Security

CALL_SYMBOL_FIRST_CHAR = 'ض'
PUT_SYMBOL_FIRST_CHAR = 'ط'
STOCK_RIGHT_SYMBOL_LAST_CHAR = 'ح'


class OptionTypeChoice(models.TextChoices):
    CALL = ('call', 'Call')
    PUT = ('put', 'Put')


def get_option_type(security):
    if is_call_option(security):
        return OptionTypeChoice.CALL
    if is_put_option(security):
        return OptionTypeChoice.PUT

    return None


def get_original_security_of_a_stock_right(security):
    if not is_stock_right_security(security):
        raise NotStockRightSecurityError
    original_security_symbol = security.symbol[:-1]
    original_security = Security.objects.filter(symbol=original_security_symbol).first()
    if not original_security:
        raise OriginalSecurityDoesNotExistsError
    return original_security


def is_stock_right_security(security):
    return security.symbol.endswith(STOCK_RIGHT_SYMBOL_LAST_CHAR)


def is_call_option(security):
    return security.symbol.startswith(CALL_SYMBOL_FIRST_CHAR)


def is_put_option(security):
    return security.symbol.startswith(PUT_SYMBOL_FIRST_CHAR)


def is_option(security):
    return is_call_option(security) or is_put_option(security)


def validate_stock_right_security_id(security_id):
    stock_right_security = Security.objects.filter(enigma_id=security_id).first()
    if not stock_right_security:
        raise InvalidSecurityIDError
    if not is_stock_right_security(stock_right_security):
        raise NotStockRightSecurityError
    return stock_right_security


def get_market_data_of_securities_for_a_date_from_core(security_list, date):
    response = requests.post(
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_MARKET_DATA_HISTORY_PATH}/',
        headers={'authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        data={'security_ids': [sec.enigma_id for sec in security_list], 'date': date},
    )

    response.raise_for_status()
    return {item['security_id']: item for item in response.json()['data']}

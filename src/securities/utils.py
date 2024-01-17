from securities.exceptions import (
    NotStockRightSecurityError,
    OriginalSecurityDoesNotExistsError,
    InvalidSecurityIDError,
)
from securities.models import Security


def get_original_security_of_a_stock_right(security):
    if not is_stock_right_security(security):
        raise NotStockRightSecurityError
    original_security_symbol = security.symbol[:-1]
    original_security = Security.objects.filter(symbol=original_security_symbol).first()
    if not original_security:
        raise OriginalSecurityDoesNotExistsError
    return original_security


def is_stock_right_security(security):
    return security.symbol.endswith('ح')


def validate_stock_right_security_id(security_id):
    stock_right_security = Security.objects.filter(enigma_id=security_id).first()
    if not stock_right_security:
        raise InvalidSecurityIDError
    if not is_stock_right_security(stock_right_security):
        raise NotStockRightSecurityError
    return stock_right_security

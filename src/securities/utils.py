import requests
from django.conf import settings
from django.db.models import Sum, Max
from requests import HTTPError

from securities.exceptions import (
    NotStockRightSecurityError,
    OriginalSecurityDoesNotExistsError,
    InvalidSecurityIDError,
)
from securities.models import Security
from securities.models.security import SecurityTypeChoices
from securities.models.underwrite_details import UnderwriteDetails
from securities.security_cache import SecurityRepository

STOCK_RIGHT_SYMBOL_LAST_CHAR = 'ح'


def get_option_type(security):
    if security.security_type not in [
        SecurityTypeChoices.OPTION,
        SecurityTypeChoices.INSURER_OPTION,
    ]:
        return None
    return security.option_detail.option_type


def get_original_security_of_a_stock_right(security):
    if not (security.security_type == SecurityTypeChoices.STOCK_RIGHT):
        raise NotStockRightSecurityError
    original_security_symbol = security.symbol[:-1]
    original_security = Security.objects.filter(symbol=original_security_symbol).first()
    if not original_security:
        raise OriginalSecurityDoesNotExistsError
    return original_security


def validate_security_id(security_id):
    security = Security.objects.filter(enigma_id=security_id).first()
    if not security:
        raise InvalidSecurityIDError
    return security


def validate_stock_right_security_id(security_id):
    stock_right_security = Security.objects.filter(enigma_id=security_id).first()
    if not stock_right_security:
        raise InvalidSecurityIDError
    if not (stock_right_security.security_type == SecurityTypeChoices.STOCK_RIGHT):
        raise NotStockRightSecurityError
    return stock_right_security


def get_market_data_of_securities_for_a_date_from_core(security_list, date):
    response = requests.post(
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
        f'{settings.ENIGMA_CORE_MD_OF_MULTIPLE_SECURITY_FOR_A_DATE_PATH}',
        headers={'authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        data={'security_ids': [sec.enigma_id for sec in security_list], 'date': date},
    )

    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    return {item['security_id']: item for item in response.json()['data']}


def get_all_price_history_a_security_from_core(security):
    response = requests.get(
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/securities/{security.enigma_id}/price_history/',
        headers={'authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
    )

    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    return response.json()['data']


def is_underwrite_security(security) -> bool:
    return UnderwriteDetails.objects.filter(security=security).exists()


def get_security_sales_dict_of_a_portfolio(
    portfolio, target_datetime, security_ids=None
):
    from actions.sales.models import Sale

    filters = {
        'portfolio': portfolio,
        'datetime__lte': target_datetime,
    }
    if security_ids:
        filters['security_id__in'] = security_ids
    sale_data = (
        Sale.objects.filter(
            **filters,
        )
        .values('datetime', 'security_id')
        .annotate(
            total_value=Sum('total_value'),
            volume=Sum('volume'),
            modified=Max('modified'),
        )
    )

    securities = SecurityRepository().get_many_by_id(
        [item['security_id'] for item in sale_data]
    )
    security_dict = {security.id: security for security in securities}

    security_sales_dict = {}
    for item in sale_data:
        sec_id = item['security_id']
        if sec_id not in security_sales_dict:
            security_sales_dict[sec_id] = []

        from actions.models import ActionTypeChoice

        security_sales_dict[sec_id].append(
            Sale(
                action_type=ActionTypeChoice.SALE,
                datetime=item['datetime'],
                modified=item['modified'],
                total_value=item['total_value'],
                volume=item['volume'],
                portfolio=portfolio,
                security=security_dict[sec_id],
            )
        )
    return security_sales_dict

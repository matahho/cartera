import requests
from django.conf import settings
from requests import HTTPError

from core.celery_config import app
from securities.exceptions import InvalidFundTypeError
from securities.models import Security
from securities.models.fund_details import FundDetail, FundTypeChoices


@app.task(
    name='update_fund_details_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_fund_details_task():
    def _extract_fund_detail_data(fund_detail_from_response):
        return {
            'security': Security.objects.get(
                enigma_id=fund_detail_from_response['security_id']
            ),
            'fund_type': _map_fund_type_to_cartera(
                fund_detail_from_response['fund_type']
            ),
        }

    all_fund_details = fetch_fund_details_from_core()
    fund_details_data = [_extract_fund_detail_data(fund) for fund in all_fund_details]
    fund_detail_objects = []
    for item in fund_details_data:
        fund_detail_objects.append(FundDetail(**item))
    FundDetail.objects.bulk_create(
        fund_detail_objects,
        update_conflicts=True,
        unique_fields=[
            'security',
        ],
        update_fields=['fund_type'],
        batch_size=5_000,
    )


def fetch_fund_details_from_core():
    page = 1
    has_next_page = True
    all_securities = []
    while has_next_page:
        url = (
            f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
            f'{settings.ENIGMA_CORE_FUND_DETAILS_LIST_PATH}/?page={page}&page_size=500'
        )
        response = requests.get(
            url, headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
        )
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
        response_data = response.json().get('data')
        all_securities.extend(response_data.get('results'))
        has_next_page = response_data.get('next')
        page += 1

    return all_securities


def _map_fund_type_to_cartera(enigma_fund_type):
    try:
        fund_type_map = {
            'fixed_income_fund': FundTypeChoices.FIXED_INCOME_FUND,
            'exchange_traded_commodity': FundTypeChoices.COMMODITY_FUND,
            'mutual_fund': FundTypeChoices.MUTUAL_FUND,
            'mixed_fund': FundTypeChoices.MIXED_FUND,
            'market_making_fund': FundTypeChoices.MARKET_MAKING_FUND,
            'venture_capital_fund': FundTypeChoices.VENTURE_CAPITAL_FUND,
            'project_finance_fund': FundTypeChoices.PROJECT_FINANCE_FUND,
            'land_and_construction_fund': FundTypeChoices.LAND_AND_CONSTRUCTION_FUND,
            'private_equity_fund': FundTypeChoices.PRIVATE_EQUITY_FUND,
            'fund_of_fund': FundTypeChoices.FUND_OF_FUND,
            'real_estate_fund': FundTypeChoices.REAL_ESTATE_FUND,
            'sectoral_equity_fund': FundTypeChoices.SECTORAL_EQUITY_FUND,
            'leveraged_equity_fund': FundTypeChoices.LEVERAGED_EQUITY_FUND,
            'index_equity_fund': FundTypeChoices.INDEX_EQUITY_FUND,
            'principal_guaranteed_fund': FundTypeChoices.PRINCIPAL_GUARANTEED_FUND,
            'supplementary_retirement_fund': FundTypeChoices.SUPPLEMENTARY_RETIREMENT_FUND,
        }
        return fund_type_map[enigma_fund_type]
    except KeyError as e:
        raise InvalidFundTypeError from e

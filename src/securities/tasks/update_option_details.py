import requests
from django.conf import settings
from requests import HTTPError

from core.celery_config import app
from securities.models import Security
from securities.models.option_details import OptionDetail


@app.task(
    name='update_option_details_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_option_details_task():
    def _extract_option_detail_data(option_detail_from_response):
        securities = Security.objects.all().in_bulk(field_name='enigma_id')
        return {
            'security': securities.get(option_detail_from_response['security_id']),
            'underlying_asset': securities.get(
                option_detail_from_response['underlying_asset_id']
            ),
            'contract_size': option_detail_from_response.get('contract_size'),
            'expiration_date': option_detail_from_response.get('expiration_date'),
            'strike_price': option_detail_from_response.get('strike_price'),
            'option_type': option_detail_from_response.get('option_type'),
        }

    all_option_details = fetch_option_details_from_core()
    option_details_data = [
        _extract_option_detail_data(security_from_response)
        for security_from_response in all_option_details
    ]
    option_detail_objects = []
    for item in option_details_data:
        option_detail_objects.append(OptionDetail(**item))
    OptionDetail.objects.bulk_create(
        option_detail_objects,
        update_conflicts=True,
        unique_fields=[
            'security',
        ],
        update_fields=['contract_size', 'strike_price'],
        batch_size=5_000,
    )


def fetch_option_details_from_core():
    page = 1
    has_next_page = True
    all_securities = []
    while has_next_page:
        url = (
            f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
            f'{settings.ENIGMA_CORE_OPTION_DETAILS_LIST_PATH}?page={page}&page_size=500'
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

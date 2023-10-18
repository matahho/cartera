import requests
from django.conf import settings

from core.celery_config import app
from securities.exceptions import InvalidIndustryException
from securities.models import Security
from securities.models.industry_choices import INDUSTRY_CHOICE


@app.task(
    name='update_security_list_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def update_security_list_task():
    def _extract_security_data(security_from_response):
        industry = security_from_response.get('industry')
        industry_choices_number = [choice[0] for choice in INDUSTRY_CHOICE]
        if industry:
            industry_id = industry.get('industry_code')
            if industry_id not in industry_choices_number:
                raise InvalidIndustryException(
                    f'Invalid Industry choice for security: {industry_id} given for '
                    f'security {security_from_response.get("id")}'
                )
        else:
            industry_id = None

        return {
            'enigma_uuid': security_from_response.get('id'),
            'name': security_from_response.get('name'),
            'symbol': security_from_response.get('symbol'),
            'industry_id': industry_id,
        }

    all_securities = fetch_security_list_from_core()
    Security.objects.bulk_create(
        [
            Security(**_extract_security_data(security_from_response))
            for security_from_response in all_securities
        ],
        update_conflicts=True,
        unique_fields=[
            'enigma_uuid',
        ],
        update_fields=['name', 'symbol', 'industry_id'],
    )


def fetch_security_list_from_core():
    page = 1
    has_next_page = True
    all_securities = []
    while has_next_page:
        url = f'{settings.ENIGMA_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_SECURITY_LIST_PATH}/?page={page}'
        response = requests.get(
            url, headers={'Authorization': f'Bearer {settings.ENIGMA_API_KEY}'}
        )
        response.raise_for_status()
        response_data = response.json().get('data')
        all_securities.extend(response_data.get('results'))
        has_next_page = response_data.get('next')
        page += 1

    return all_securities

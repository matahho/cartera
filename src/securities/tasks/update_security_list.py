import requests
from django.conf import settings
from django.utils import timezone

from core.celery_config import app
from securities import price
from securities.exceptions import InvalidIndustryException
from securities.models import Security
from securities.models.industry_choices import INDUSTRY_CHOICE


@app.task(
    name='update_security_list_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_security_list_task():
    def _extract_security_data(security_from_response):
        industry = security_from_response.get('industry')
        industry_choices = [choice[0] for choice in INDUSTRY_CHOICE]
        if industry:
            industry_code = str(industry.get('industry_code'))
            if industry_code not in industry_choices:
                raise InvalidIndustryException(
                    f'Invalid Industry choice for security: {industry_code} given for '
                    f'security {security_from_response.get("id")}'
                )
        else:
            industry_code = None

        return {
            'enigma_id': security_from_response.get('id'),
            'name': security_from_response.get('name'),
            'symbol': security_from_response.get('symbol'),
            'industry_code': industry_code,
            'live_last_price': security_from_response.get('latest_last_price'),
            'live_close_price': security_from_response.get('latest_close_price'),
            'yesterday_price': security_from_response.get('yesterday_price'),
        }

    all_securities = fetch_security_list_from_core()
    securities_data = [
        _extract_security_data(security_from_response)
        for security_from_response in all_securities
    ]
    security_objects = []
    for item in securities_data:
        security_objects.append(
            Security(
                **{key: item[key] for key in item.keys() if key != 'yesterday_price'}
            )
        )
    Security.objects.bulk_create(
        security_objects,
        update_conflicts=True,
        unique_fields=[
            'enigma_id',
        ],
        update_fields=[
            'name',
            'symbol',
            'industry_code',
            'live_last_price',
            'live_close_price',
        ],
    )
    for security_data in securities_data:
        if security_data['live_close_price'] is not None:
            price.set_cache_close_price_of_a_security_for_a_date(
                security_data['enigma_id'],
                timezone.now().date().strftime(settings.DATE_STR_FORMAT),
                security_data['live_close_price'],
            )
        if security_data['yesterday_price'] is not None:
            price.set_cache_yesterday_price_of_a_security_for_a_date(
                security_data['enigma_id'],
                timezone.now().date().strftime(settings.DATE_STR_FORMAT),
                security_data['yesterday_price'],
            )


def fetch_security_list_from_core():
    page = 1
    has_next_page = True
    all_securities = []
    while has_next_page:
        url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_SECURITY_LIST_PATH}/?page={page}'
        response = requests.get(
            url, headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'}
        )
        response.raise_for_status()
        response_data = response.json().get('data')
        all_securities.extend(response_data.get('results'))
        has_next_page = response_data.get('next')
        page += 1

    return all_securities

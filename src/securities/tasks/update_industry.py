import logging
import requests
from django.conf import settings
from requests import HTTPError
from core.celery_config import app
from securities.models.industry import Industry

logger = logging.getLogger('django')


@app.task(
    name='update_industry_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_industry_task():
    industries_from_core = fetch_industry_from_core()

    industries = [
        Industry(industry_code=industry['industry_code'], name=industry['name'])
        for industry in industries_from_core
    ]

    created = Industry.objects.bulk_create(
        industries,
        update_conflicts=True,
        update_fields=['name'],
        unique_fields=['industry_code'],
    )

    for industry in created:
        logger.info(
            f'Industry processed - Code: {industry.industry_code}, '
            f'Name: {industry.name}'
        )


def fetch_industry_from_core():
    url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_INDUSTRY_LIST_PATH}/'
    response = requests.get(
        url, headers={'Authorization': f'Bearer {settings.ENIGMA_INDUSTRY_API_KEY}'}
    )
    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    industries_from_core = response.json()['data']

    return industries_from_core

import requests
from django.conf import settings
from requests import HTTPError

from core.celery_config import app
from xtra.market_data import (
    replace_market_indices_to_cache,
)


@app.task(
    name='update_market_indices_task',
    routing_key=settings.SECURITIES_ROUTING_KEY,
)
def update_market_indices_task():
    all_indices = fetch_market_indices_from_core()
    replace_market_indices_to_cache(all_indices)


def fetch_market_indices_from_core():
    url = f'{settings.PRESTO_BASE_URL}/api/v1/{settings.PRESTO_MARKET_INDICES_PATH}/'
    response = requests.get(url)
    try:
        response.raise_for_status()
    except HTTPError as e:
        raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
    response_data = response.json()
    return response_data

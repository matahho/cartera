import requests
from django.conf import settings
from rest_framework import status


def get_price_of_security_for_a_date(security_enigma_id, date):
    price_response = fetch_security_price_from_core(security_enigma_id, date)
    return price_response.get('close_price', None)


def fetch_security_price_from_core(security_enigma_id, date):
    url = f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/securities/{security_enigma_id}/price/'
    response = requests.get(
        url,
        headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        params={'date': str(date)},
    )
    response.raise_for_status()
    if response.status_code == status.HTTP_204_NO_CONTENT:
        return {}
    response_data = response.json().get('data')
    return response_data

import pytest


@pytest.fixture
def market_change_log_api_response(determined_security, industry_one_security):
    bourse_id = 1
    fara_bourse_id = 2
    return {
        'data': {
            'next': False,
            'previous': False,
            'count': 3,
            'page': 1,
            'total_pages': 1,
            'results': [
                {
                    'active_market_id': bourse_id,
                    'security_id': determined_security.enigma_id,
                    'date': '2018-01-01',
                },
                {
                    'active_market_id': fara_bourse_id,
                    'security_id': industry_one_security.enigma_id,
                    'date': '2020-01-01',
                },
                {
                    'active_market_id': bourse_id,
                    'security_id': industry_one_security.enigma_id,
                    'date': '2023-01-01',
                },
            ],
            'page_size': 20,
        },
        'message': '',
        'status': 'succeed',
    }

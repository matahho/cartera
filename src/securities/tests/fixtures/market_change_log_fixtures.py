import datetime

import pytest

from securities.models import SecurityMarketChangeLog
from securities.models.market_change_log import MarketChoice


@pytest.fixture
def market_change_log_api_response(determined_security, industry_one_security):
    bourse_id = 32
    fara_bourse_id = 31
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


@pytest.fixture
def security_with_multiple_market_change(determined_security):
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2010, 10, 10),
        active_market=MarketChoice.FARA_BOURSE,
        security=determined_security,
    )
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2021, 10, 10),
        active_market=MarketChoice.BOURSE,
        security=determined_security,
    )
    return determined_security


@pytest.fixture
def multiple_securities_with_multiple_market_changes(securities):
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2010, 10, 10),
        active_market=MarketChoice.FARA_BOURSE,
        security=securities[0],
    )
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2017, 10, 10),
        active_market=MarketChoice.BOURSE,
        security=securities[0],
    )
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2019, 10, 10),
        active_market=MarketChoice.FARA_BOURSE,
        security=securities[2],
    )
    SecurityMarketChangeLog.objects.create(
        date=datetime.date(2022, 10, 10),
        active_market=MarketChoice.FARA_BOURSE,
        security=securities[4],
    )
    return securities

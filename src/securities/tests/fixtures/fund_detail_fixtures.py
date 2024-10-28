import pytest


@pytest.fixture
def mocked_fetch_fund_details(fund_security):
    return [
        {
            'fund_type': 'market_making_fund',
            'security_id': fund_security.enigma_id,
        }
    ]

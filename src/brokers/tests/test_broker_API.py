import pytest
from rest_framework.reverse import reverse

# from brokers.models import Broker


class TestBrokerAPI:
    @pytest.mark.django_db()
    def test_someBrokerExists_listAPICalled_allListedCorrectly(
        self, brokers, api_client_with_auth_header, snapshot, single_portfolio
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:brokers:brokers-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        assert response.status_code == 200
        snapshot.assert_match(response.json())

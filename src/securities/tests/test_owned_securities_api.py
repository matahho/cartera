import pytest
from rest_framework.reverse import reverse


class TestOwnedSecuritiesAPI:
    @pytest.mark.django_db()
    def test_portfolioWithOwnedSecuritiesExists_ownedSecuritiesCalled_allOK(
        self, portfolio_with_owned_securities, api_client_with_auth_header, snapshot
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:owned-securities',
                kwargs={'portfolio_uuid': portfolio_with_owned_securities.uuid},
            )
        )
        assert response.status_code == 200
        snapshot.assert_match(response.content)

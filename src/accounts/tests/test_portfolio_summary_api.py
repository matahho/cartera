import datetime
from unittest import mock

import pytest
from django.conf import settings
from django.utils import timezone
from django.utils.timezone import make_aware
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from actions.buys.models import Buy
from actions.security_deposits.models import SecurityDeposit


@pytest.fixture
def api_client_with_api_key_header():
    api_client = APIClient()
    api_client.credentials(
        HTTP_X_API_KEY=settings.ENIGMA_API_KEY_TO_FETCH_INFO_FROM_CARTERA
    )
    return api_client


@pytest.fixture
def buys_for_summary_api_tests(
    industry_one_security, single_portfolio, industry_two_security
):
    return [
        Buy.objects.create_manual(
            security=industry_one_security,
            volume=1000,
            total_value=1000 * 100,
            inoperative_price=100,
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 13, 00, 00)),
        ),
        Buy.objects.create_manual(
            security=industry_two_security,
            volume=1000,
            total_value=1000 * 100,
            inoperative_price=100,
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 13, 00, 00)),
        ),
    ]


class TestPortfolioSummaryAPI:
    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_aUserWithSomePortfoliosExists_userPortfoliosAPICalled_listOfPortfoliosReturned(
        self,
        mock_get_client_ip,
        api_client_with_api_key_header,
        snapshot,
        user,
        portfolios,
    ):
        response = api_client_with_api_key_header.get(
            reverse(
                'accounts:user-portfolios',
                kwargs={'enigma_id': user.enigma_id},
            ),
        )
        response_json = response.json()
        snapshot.assert_match(response_json)

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_aUserWithSomePortfoliosExists_userPortfoliosAPICalled_emptylistReturned(
        self, mock_get_client_ip, api_client_with_api_key_header, snapshot, user
    ):
        response = api_client_with_api_key_header.get(
            reverse(
                'accounts:user-portfolios',
                kwargs={'enigma_id': user.enigma_id},
            ),
        )
        response_json = response.json()
        snapshot.assert_match(response_json)

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_aUserWithSomePortfoliosExists_userPortfoliosAPICalledWithWrongEnigmaID_userNotFoundErrorResponded(
        self, mock_get_client_ip, api_client_with_api_key_header, snapshot, user
    ):
        some_invalid_enigma_id = 1111111
        response = api_client_with_api_key_header.get(
            reverse(
                'accounts:user-portfolios',
                kwargs={'enigma_id': some_invalid_enigma_id},
            ),
        )
        assert response.status_code == 404

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_aUserWithSomePortfoliosExists_userPortfoliosAPICalledWithInvalidEnigmaIDFormat_badRequestErrorResponded(
        self, mock_get_client_ip, api_client_with_api_key_header, snapshot, user
    ):
        some_enigma_id_with_invalid_format = '8386d786-bcd4-4a3b-87fe-a83c2a15390d'
        response = api_client_with_api_key_header.get(
            reverse(
                'accounts:user-portfolios',
                kwargs={'enigma_id': some_enigma_id_with_invalid_format},
            ),
        )
        assert response.status_code == 400

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_aUserWithSomePortfoliosExists_userPortfoliosAPICalledWithoutAPIKey_notAuthenticatedResponseReturned(
        self, snapshot, user
    ):
        api_client = APIClient()
        api_client.credentials(
            HTTP_X_API_KEY='SomeFakeApiKey',
        )
        response = api_client.get(
            reverse(
                'accounts:user-portfolios',
                kwargs={'enigma_id': user.enigma_id},
            ),
        )
        assert response.status_code == 401

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_portfolioWithNoSecurities_portfolioSecuritiesAPICalled_emptylistReturned(
        self,
        mock_get_client_ip,
        api_client_with_api_key_header,
        snapshot,
        user,
        securities,
        single_portfolio,
        buys_for_summary_api_tests,
    ):
        response = api_client_with_api_key_header.get(
            reverse(
                'portfolios:securities:security-summary',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.json())

    @mock.patch('core.utils.get_client_ip.get_client_ip', return_value='127.0.0.1')
    @pytest.mark.django_db
    def test_portfolioWithSomeSecurities_portfolioSecuritiesAPICalled_listofSecuritiesReturned(
        self,
        mock_get_client_ip,
        api_client_with_api_key_header,
        snapshot,
        user,
        securities,
        single_portfolio,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )

        response = api_client_with_api_key_header.get(
            reverse(
                'portfolios:securities:security-summary',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.json())

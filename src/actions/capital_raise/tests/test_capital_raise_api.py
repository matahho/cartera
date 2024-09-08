import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice


class TestCapitalRaiseAPI:
    @pytest.mark.django_db()
    def test_capitalRaiseExists_deleteAPICalled_capitalRaisedDeleted(
        self, single_portfolio, capital_raise, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_capitalRaiseExists_updateAPICalled_capitalRaiseUpdatedCorrectly(
        self, snapshot, single_portfolio, capital_raise, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'outsiders_equity_amount': 60_000,
                'share_premium_amount': 1_000,
                'accumulated_profit_amount': 2_000,
                'retained_earnings_amount': 3_000,
                'revaluation_amount': 4_000,
                'owned_share_count_before_raise': 200,
                'market_cap_before_raise': 700_000,
                'capital_before_raise': 200_000,
            },
        )
        snapshot.assert_match(response.content)
        assert CapitalRaise.objects.all().count() == 1
        capital_raise = CapitalRaise.objects.first()
        assert capital_raise.outsiders_equity_amount == 60_000
        assert capital_raise.share_premium_amount == 1_000
        assert capital_raise.accumulated_profit_amount == 2_000
        assert capital_raise.retained_earnings_amount == 3_000
        assert capital_raise.revaluation_amount == 4_000
        assert capital_raise.owned_share_count_before_raise == 200
        assert capital_raise.market_cap_before_raise == 700_000
        assert capital_raise.capital_before_raise == 200_000

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidSharePremiumData_BadRequestErrorReturnedByDRFExHandler(
        self, snapshot, single_portfolio, capital_raise, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'accumulated_profit_amount': -10,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)


class TestCapitalRaiseRegistrationAPI:
    @pytest.mark.django_db()
    def test_capitalRaiseRegistrationExists_deleteAPICalled_capitalRaisedRegistrationDeleted(
        self, single_portfolio, capital_raise_registration, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raise-registrations-detail',
                kwargs={
                    'uuid': capital_raise_registration.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaiseRegistration.objects.exists()

    @pytest.mark.django_db()
    def test_capitalRaiseRegistrationExists_updateAPICalled_registrationUpdatedCorrectly(
        self,
        snapshot,
        single_portfolio,
        capital_raise_registration,
        api_client_with_auth_header,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raise-registrations-detail',
                kwargs={
                    'uuid': capital_raise_registration.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'registered_bonus_share_counts': 269,
                'datetime': datetime.datetime(2023, 10, 10, 10, 10, 10),
            },
        )
        snapshot.assert_match(response.content)
        assert CapitalRaiseRegistration.objects.all().count() == 1
        capital_raise_registration = CapitalRaiseRegistration.objects.first()
        assert capital_raise_registration.registered_bonus_share_counts == 269
        assert capital_raise_registration.datetime == datetime.datetime(
            2023, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
        )
        assert capital_raise_registration.actor == ActorChoice.MANUAL

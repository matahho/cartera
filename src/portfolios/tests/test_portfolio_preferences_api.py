from uuid import UUID

import pytest
from django.utils import timezone
from rest_framework.reverse import reverse

from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.preferences_utils import get_portfolio_preferences


class TestPortfolioPreferencesAPI:
    @staticmethod
    def get_preferences_url(portfolio):
        return reverse(
            'portfolios:preferences', kwargs={'portfolio_uuid': portfolio.uuid}
        )

    @pytest.mark.django_db()
    def test_portfolioExists_preferencesCreateAPICalled_prefrencesCreated(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': brokers[0].uuid,
            },
        )
        assert PortfolioPreferencesLog.objects.count() == 1
        preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )
        assert preferences.interest_rate == 0.69
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithPreferencesExists_preferencesCreateAPICalledAgain_newPreferencesCreated(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': brokers[0].uuid,
            },
        )
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.70,
                'return_rate_formula': 'mwrr',
                'default_broker_id': brokers[0].uuid,
            },
        )
        preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )
        assert preferences.interest_rate == 0.70
        assert PortfolioPreferencesLog.objects.count() == 2
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithSinglePreferencesExists_preferencesGetAPICalled_correctPreferencesReturned(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio, interest_rate=0.12
        )
        response = api_client_with_auth_header.get(
            self.get_preferences_url(single_portfolio),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithNoPreferencesExists_preferencesGETAPICalled_defaultPreferencesReturned(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.get(
            self.get_preferences_url(single_portfolio),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithPreferencesExists_preferencesCreateAPICalledToChangeDefaultBroker_defaultBrokerIsUpdated(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': brokers[1].uuid,
            },
        )
        assert response.status_code == 201
        preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )

        assert str(preferences.default_broker.uuid) == str(brokers[1].uuid)

        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': brokers[2].uuid,
            },
        )
        assert response.status_code == 201
        updated_preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )
        assert str(updated_preferences.default_broker.uuid) == str(brokers[2].uuid)
        assert PortfolioPreferencesLog.objects.count() == 2

    @pytest.mark.django_db()
    def test_portfolioExists_preferencesCreateAPICalledWithInvalidBrokerUUID_prefrencesCreated(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': UUID('f5cab324-665c-49a7-b4a5-6ba823982200'),
            },
        )
        assert PortfolioPreferencesLog.objects.count() == 0
        assert response.status_code == 400
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_preferencesCreateAPICalledWithoutPassingBrokerUUID_errorReturned(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={'interest_rate': 0.69, 'return_rate_formula': 'mwrr'},
        )
        assert PortfolioPreferencesLog.objects.count() == 0
        assert response.status_code == 400
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_preferencesCreateAPICalledWithBrokerUUIDPassedAsNone_errorReturned(
        self, single_portfolio, api_client_with_auth_header, brokers, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={
                'interest_rate': 0.69,
                'return_rate_formula': 'mwrr',
                'default_broker_id': None,
            },
        )
        assert PortfolioPreferencesLog.objects.count() == 0
        assert response.status_code == 400
        snapshot.assert_match(response.content)

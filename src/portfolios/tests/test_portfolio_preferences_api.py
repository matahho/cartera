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
        self, single_portfolio, api_client_with_auth_header, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={'stock_sale_commission_rate': 0.69},
        )
        assert PortfolioPreferencesLog.objects.count() == 1
        preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )
        assert preferences.stock_sale_commission_rate == 0.69
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithPreferencesExists_preferencesCreateAPICalledAgain_newPreferencesCreated(
        self, single_portfolio, api_client_with_auth_header, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={'stock_sale_commission_rate': 0.69},
        )
        response = api_client_with_auth_header.post(
            self.get_preferences_url(single_portfolio),
            data={'stock_sale_commission_rate': 0.70},
        )
        preferences = get_portfolio_preferences(
            portfolio=single_portfolio, date=timezone.now().date()
        )
        assert preferences.stock_sale_commission_rate == 0.70
        assert PortfolioPreferencesLog.objects.count() == 2
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithSinglePreferencesExists_preferencesGetAPICalled_correctPreferencesReturned(
        self, single_portfolio, api_client_with_auth_header, snapshot
    ):
        PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio, stock_sale_commission_rate=0.12
        )
        response = api_client_with_auth_header.get(
            self.get_preferences_url(single_portfolio),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithNoPreferencesExists_preferencesGETAPICalled_defaultPreferencesReturned(
        self, single_portfolio, api_client_with_auth_header, snapshot
    ):
        assert PortfolioPreferencesLog.objects.count() == 0
        response = api_client_with_auth_header.get(
            self.get_preferences_url(single_portfolio),
        )
        snapshot.assert_match(response.content)

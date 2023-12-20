import datetime

import pytest
from rest_framework.reverse import reverse

from balance.models import BalanceChange
from portfolios.models import Portfolio, PortfolioStatistics
from securities.models import SecurityAggregation


class TestPortfolioAPI:
    @pytest.mark.django_db()
    def test_getPortfolioList_noCondition_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5

    @pytest.mark.django_db()
    def test_postPortfolio_createWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'), data={'name': 'created_portfolio'}
        )

        assert response.status_code == 201

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))
        assert response.status_code == 200
        assert len(response.data) == 6
        assert response.data[0]['name'] == 'created_portfolio'

    @pytest.mark.django_db()
    def test_postPortfolio_createPortfolioManagerAsInput_portfolioManagerInputIgnored(
        self,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'),
            data={'name': 'created_portfolio', 'portfolio_manager': 2},
        )

        assert response.status_code == 201

        api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))
        assert Portfolio.objects.first().portfolio_manager == user

    @pytest.mark.django_db()
    def test_postPortfolio_createWithExistingName_errorReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'), data={'name': portfolios[0].name}
        )

        assert response.status_code == 400
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_putPortfolio_updateWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.put(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio'},
        )

        assert response.status_code == 200

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['name'] == 'updated_portfolio'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_deletePortfolio_withName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.delete(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
        )

        assert response.status_code == 204

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 4

        for i, portfo in enumerate(response.data):
            assert portfo['name'] == f'porfto{4 - i}'


class TestPortfoliosAggregatedStatisticsAPI:
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfolioExists_aggregatedStatisticsAPICalled_correctResponseReturned(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
    ):
        SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=1000,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=1000,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=700,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=500,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[0],
            date=datetime.date(2023, 1, 1),
            units=100,
            nav_per_unit=1000,
            aum=100_000,
            return_rate=0,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[0],
            change_amount=1000,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[0],
            change_amount=2000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[1],
            change_amount=1000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[1],
            change_amount=-8000,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            action=dummy_action,
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[0],
            date=datetime.date(2023, 1, 2),
            units=100,
            nav_per_unit=1050,
            aum=105_000,
            return_rate=0.15,
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[1],
            date=datetime.date(2023, 1, 2),
            units=100,
            nav_per_unit=1010,
            aum=101_000,
            return_rate=0.1,
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-aggregated-statistics',
            )
        )

        snapshot.assert_match(response.content)

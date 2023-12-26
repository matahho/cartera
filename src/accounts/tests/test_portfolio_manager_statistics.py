import datetime

import pytest
from rest_framework.reverse import reverse

from balance.models import BalanceChange
from portfolios.models import PortfolioStatistics
from securities.models import SecurityAggregation


class TestPortfolioManagerStatisticsAPI:
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned(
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
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[1],
            date=datetime.date(2023, 1, 2),
            units=100,
            nav_per_unit=1010,
            aum=101_000,
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-performance',
            )
        )
        snapshot.assert_match(response.content)

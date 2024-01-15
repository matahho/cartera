import pytest
from rest_framework.reverse import reverse

from securities.models import SecurityAggregation, SecurityPerformance


class TestPortfolioManagerSecurityAPI:
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerSecuritiesAPICalled_correctResponseReturned(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
    ):
        agg_1 = SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=1000,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_1, cost=1000 * 100, sold_volume=0, sold_value=0
        )
        agg_2 = SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=1000,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_2,
            cost=2000 * 100,
            sold_volume=1000,
            sold_value=1000 * 110,
        )

        agg_3 = SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=700,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_3,
            cost=2000 * 100,
            sold_volume=500,
            sold_value=500 * 80,
        )
        agg_4 = SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=500,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_4,
            cost=2000 * 100,
            sold_volume=1000,
            sold_value=500 * 200,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioManagerWithNetZeroSecurityAggregationExists_portfolioManagerSecuritiesAPICalled_noError(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
    ):
        agg_1 = SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=0,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_1, cost=1000 * 100, sold_volume=0, sold_value=0
        )
        agg_2 = SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=0,
            total_non_tradable_volume=0,
            portfolio=portfolios[0],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_2,
            cost=2000 * 100,
            sold_volume=1000,
            sold_value=1000 * 110,
        )

        agg_3 = SecurityAggregation.objects.create(
            security=industry_one_security,
            total_tradable_volume=0,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_3,
            cost=2000 * 100,
            sold_volume=500,
            sold_value=500 * 80,
        )
        agg_4 = SecurityAggregation.objects.create(
            security=industry_two_security,
            total_tradable_volume=0,
            total_non_tradable_volume=0,
            portfolio=portfolios[1],
        )
        SecurityPerformance.objects.create(
            security_aggregation=agg_4,
            cost=2000 * 100,
            sold_volume=1000,
            sold_value=500 * 200,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
        )
        snapshot.assert_match(response.content)

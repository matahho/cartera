import datetime
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from securities.models import SecurityAggregation, SecurityPerformance


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestPortfolioManagerSecurityAPI:
    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 4578,
    )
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

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 4578,
    )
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

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 4578,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalled_correctResponseReturned(
        self, securities, portfolios, api_client_with_auth_header, snapshot
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[0],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=portfolios[0],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[1],
            portfolio=portfolios[0],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[2],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[1],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=portfolios[1],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[1],
            portfolio=portfolios[1],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[2],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 4578,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalledWithTargetDate_correctResponseReturned(
        self, securities, portfolios, api_client_with_auth_header, snapshot
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[1],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=5),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[2],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=6),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[0],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=portfolios[0],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[1],
            portfolio=portfolios[0],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[2],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[1],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=portfolios[1],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[1],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[1],
            portfolio=portfolios[1],
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[2],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
            + f'?target_date={(timezone.now() - timezone.timedelta(days=4)).date()}'
        )
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
            + f'?target_date={(timezone.now() - timezone.timedelta(days=6)).date()}'
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 1000 * y.day,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalledWithTargetDate_correctClosePricedReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        portfolios,
        securities,
    ):
        target_datetime = datetime.datetime(2024, 1, 1, 12, 0, 0) - timezone.timedelta(
            days=5
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[0],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=target_datetime,
        )
        SecurityDeposit.objects.create_manual(
            portfolio=portfolios[1],
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=target_datetime,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
            + f'?target_date={target_datetime.date()}'
        )
        snapshot.assert_match(response.content)

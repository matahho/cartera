import datetime
import zoneinfo
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework.reverse import reverse

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.stock_right_usages.models import StockRightUsage


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestPortfolioManagerSecurityAPI:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 4578,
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
        industries,
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=1000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )

        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 110,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=1200,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )

        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=500,
            total_value=500 * 80,
            security=industry_one_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=1500,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 100,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 4578,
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
        industries,
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=1000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 100,
            security=industry_one_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 110,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=500,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=500,
            total_value=500 * 80,
            security=industry_one_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=1000,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=1000,
            total_value=500 * 200,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            ),
            data={'include_sold': 1},
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 4578,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithNetZeroSecurityExists_portfolioManagerSecuritiesAPICalledWithExcludeSold_emptyResponse(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=1000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 100,
            security=industry_one_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 110,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=500,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_one_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=500,
            total_value=500 * 80,
            security=industry_one_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=1000,
            inoperative_price=2000,
            total_value=2000 * 100,
            security=industry_two_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=1000,
            total_value=500 * 200,
            security=industry_two_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            ),
            data={'include_sold': 0},
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 4578,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalled_correctResponseReturned(
        self,
        securities,
        portfolios,
        api_client_with_auth_header,
        snapshot,
        industries,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 4578,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalledWithTargetDate_correctResponseReturned(
        self,
        securities,
        portfolios,
        api_client_with_auth_header,
        snapshot,
        industries,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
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
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
            owned_shares_count_before_raise=2000,
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[2],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        target_date = (
            (timezone.now() - timezone.timedelta(days=4))
            .astimezone(tz=zoneinfo.ZoneInfo('Asia/Tehran'))
            .date()
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
            + f'?target_date={target_date}'
        )

        snapshot.assert_match(response.content)
        target_date = (
            (timezone.now() - timezone.timedelta(days=6))
            .astimezone(tz=zoneinfo.ZoneInfo('Asia/Tehran'))
            .date()
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:securities',
            )
            + f'?target_date={target_date}'
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 1000 * y.day,
    )
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultipleActions_securitiesAPICalledWithTargetDate_correctClosePricedReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        portfolios,
        securities,
        industries,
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

    @pytest.mark.django_db()
    def test_emptyPortfolio_stocksRightUsageCreated_securitiesportfolioManagerPerformanceCalculatedCorrectly(
        self,
        determined_security,
        stock_right_security_with_original_security,
        portfolios,
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            volume=1000,
            inoperative_price=2000,
            total_value=1000 * 2000,
            security=determined_security,
            datetime=datetime.datetime(2023, 10, 9, 12, 0, 0),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=determined_security,
            datetime=datetime.datetime(2023, 10, 9, 12, 0, 0),
        )

        StockRightUsage.objects.create_manual(
            original_security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            used_volume=2000,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        )

        StockRightUsage.objects.create_manual(
            original_security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            used_volume=3000,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        )

        portfolio_manger_adaptor = PortfolioManagerSecurityAdapter(
            portfolio_manager=portfolios[0].portfolio_manager,
            security=determined_security,
        )

        security_performance = portfolio_manger_adaptor.aggregated_performance
        assert (
            security_performance.cost
            == 2000 * 2000 + 1000 * 2000 + 2000 * 1000 + 3000 * 1000
        )
        assert security_performance.sold_volume == 0
        assert security_performance.cost_per_share == 11_000_000 / 8_000

import datetime
import zoneinfo
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from core.redis import redis_db
from securities.models.fund_details import FundDetail, FundTypeChoices


@pytest.fixture()
def actions_for_performance(securities, single_portfolio):
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        deposit_volume=2000,
        deposit_price=2000,
        total_paid_amount=2000 * 2000,
        issuance_nav_per_unit=100,
        security=securities[0],
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    CapitalRaise.objects.create_manual(
        security=securities[0],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=timezone.now() - timezone.timedelta(days=2),
        owned_shares_count_before_raise=2000,
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=900,
        total_value=2000 * 900,
        security=securities[0],
        datetime=timezone.now() - timezone.timedelta(days=1),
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
    CapitalRaise.objects.create_manual(
        security=securities[1],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=timezone.now() - timezone.timedelta(days=2),
        owned_shares_count_before_raise=2000,
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[2],
        datetime=timezone.now() - timezone.timedelta(days=3),
    )


@pytest.fixture
def net_zero_security_actions(single_portfolio, determined_security):
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=determined_security,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=determined_security,
        datetime=timezone.now() - timezone.timedelta(days=2),
    )


class TestSecurityPerformanceAPI:
    def setup_method(self):
        redis_db.flushall()

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformance_allOK(
        self,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        industries,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformance_noErrorHappens(
        self,
        net_zero_security_actions,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        industries,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'include_sold': 1},
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformanceWithExcludeSold_emptyResponseReturned(
        self,
        net_zero_security_actions,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'include_sold': 0},
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformanceWithDate_allOK(
        self,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
        industries,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=5),
        )

        target_date = (
            (timezone.now() - timezone.timedelta(days=5))
            .astimezone(tz=zoneinfo.ZoneInfo('Asia/Tehran'))
            .date()
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={target_date}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 1000 * y.day,
    )
    @pytest.mark.django_db()
    def test_portfolioWithMultipleActionsOnMultipleSecurities_listPortfolioPerformanceByDate_correctClosePricedReturned(
        self,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
        industries,
    ):
        target_datetime = datetime.datetime(2024, 1, 1, 12, 0, 0) - timezone.timedelta(
            days=5
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=target_datetime,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={target_datetime.date()}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioWithActionsExist_listPortfolioPerformance_fundTypeReturnedCorrectly(
        self,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        industries,
        fund_security,
    ):
        FundDetail.objects.create(
            security=fund_security,
            fund_type=FundTypeChoices.FIXED_INCOME_FUND,
        )

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=fund_security,
            datetime=timezone.now(),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()[0].get('fund_type') == FundTypeChoices.FIXED_INCOME_FUND

        snapshot.assert_match(response.json())

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_fundWithoutFundDetailExists_listPortfolioPerformance_noneReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        industries,
        fund_security,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=fund_security,
            datetime=timezone.now(),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()[0].get('fund_type') is None

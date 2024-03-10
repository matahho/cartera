from unittest import mock

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from securities.models import SecurityPerformance, SecurityAggregation


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestSecurityPerformanceTask:
    @pytest.mark.django_db()
    @mock.patch(
        'securities.tasks.security_aggregation_tasks.update_security_aggregation_task.delay'
    )
    def test_emptyPortfolio_buyCreated_securityPerformanceTaskCalled(
        self, mocked_task, single_portfolio, securities
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=200,
            security=securities[0],
            datetime=timezone.now(),
            inoperative_price=1000,
            total_value=1000 * 200,
        )

        mocked_task.assert_called_once()

    @pytest.mark.django_db()
    def test_emptyPortfolio_buyCreated_securityPerformanceCalculatedCorrectly(
        self, single_portfolio, securities
    ):
        buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=200,
            security=securities[0],
            datetime=timezone.now(),
            inoperative_price=1000,
            total_value=200 * 1000,
        )

        security_aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )

        performance = SecurityPerformance.objects.get(
            security_aggregation=security_aggregation
        )
        assert performance.cost == buy.total_value

    @pytest.mark.django_db()
    def test_emptyPortfolio_multipleActionCreated_securityPerfromanceCalculatedCorrectly(
        self, single_portfolio, securities
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=single_portfolio,
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=1,
            issuance_nav_per_unit=100,
            total_paid_amount=2000 * 2000,
            security=securities[0],
            datetime=timezone.now(),
        )

        security_aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )

        performance = SecurityPerformance.objects.get(
            security_aggregation=security_aggregation
        )
        assert performance.cost == 6_000_000
        assert performance.sold_volume == 2000
        assert performance.sold_value == 2000 * 900

    @pytest.mark.django_db()
    def test_emptyPortfolio_multipleActionCreatedAndDeleted_securityPerformanceCalculatedCorrectly(
        self, single_portfolio, securities
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        CapitalRaise.objects.create_manual(
            security=securities[0],
            portfolio=single_portfolio,
            owned_share_count_before_raise=2000,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=5_000_000_000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1000,
            issued_units=1000,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=1500,
            inoperative_price=900,
            total_value=1500 * 900,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        to_delete = Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=1000,
            total_value=2000 * 1000,
            security=securities[0],
            datetime=timezone.now(),
        )
        to_delete.delete()
        security_aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )

        performance = SecurityPerformance.objects.get(
            security_aggregation=security_aggregation
        )
        assert performance.cost == 2_000_000
        assert performance.sold_volume == 1500
        assert performance.sold_value == 1500 * 900

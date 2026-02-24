import datetime

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.dps.models import DPS
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.security_performance import SecurityPerformance
from securities.visitors import StockPerformanceActionVisitor


class TestStockPerformanceVisitor:
    @pytest.mark.django_db()
    def test_multipleActionExists_visitAllActions_correcttlyCalculated(
        self, single_portfolio, determined_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=determined_security,
            portfolio=single_portfolio,
            target_datetime=timezone.now(),
        )
        visitor = StockPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=23_088,
                volume=1_000,
                total_value=1_000 * 23_088,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            SecurityWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                withdrawal_price=23_000,
                withdrawal_volume=1000,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
                redemption_nav_per_unit=1,
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            DPS.objects.create_manual(
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
                dividend_per_share=2000,
                security=determined_security,
                share_count=100,
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 23_000 * 1_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 1_000
        assert visitor.security_performance.total_spent_since_first_action == 1_000 * (
            20_000 + 23_088
        )
        assert visitor.security_performance.dps == 100 * 2000

    @pytest.mark.django_db()
    def test_multipleActionExists_visitAllActions_correcttlyCalculated2(
        self, single_portfolio, determined_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=determined_security,
            portfolio=single_portfolio,
            target_datetime=timezone.now(),
        )
        visitor = StockPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = [
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                deposit_price=23_088,
                deposit_volume=1_000,
                total_paid_amount=1_000 * 15_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
                issuance_nav_per_unit=1,
            ),
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=23_000,
                volume=1000,
                total_value=22_950 * 1_000,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            DPS.objects.create_manual(
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 6, 13, 0, 0),
                dividend_per_share=1000,
                security=determined_security,
                share_count=100,
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 22_950 * 1_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 1_000
        assert visitor.security_performance.total_spent_since_first_action == 1_000 * (
            20_000 + 15_000
        )
        assert visitor.security_performance.dps == 100 * 1000

    @pytest.mark.django_db()
    def test_buyAndCostAmendmentExistForStock_visitAllActions_correcttlyCalculated(
        self, single_portfolio, determined_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=determined_security,
            portfolio=single_portfolio,
            target_datetime=timezone.now(),
        )
        visitor = StockPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                change_amount=100,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 23_000 + 100
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.total_spent_since_first_action
            == 100 + 23_000_000
        )

    @pytest.mark.django_db()
    def test_buyAndCostAmendmentWithNegativeValueExistForStock_visitAllActions_correcttlyCalculated(
        self, single_portfolio, determined_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=determined_security,
            portfolio=single_portfolio,
            target_datetime=timezone.now(),
        )
        visitor = StockPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                change_amount=-1_000_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 22_000
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert visitor.security_performance.total_spent_since_first_action == 22_000_000

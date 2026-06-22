import datetime

import pytest

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.security_performance import SecurityPerformance
from securities.utils import get_original_security_of_a_stock_right
from securities.visitors import (
    StockRightPerformanceActionVisitor,
)


class TestStockRightPerformanceVisitor:
    @pytest.mark.django_db()
    def test_multipleActionExistsForStockRight_visitAllActions_correcttlyCalculated(
        self, single_portfolio, stock_right_security_with_original_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            target_datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        )
        visitor = StockRightPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        original_security = get_original_security_of_a_stock_right(
            stock_right_security_with_original_security
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=23_088,
                volume=1_000,
                total_value=1_000 * 23_088,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            SecurityWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                withdrawal_price=23_000,
                withdrawal_volume=500,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
                redemption_nav_per_unit=1,
            ),
            StockRightUsage.objects.create_manual(
                portfolio=single_portfolio,
                stock_right_security=stock_right_security_with_original_security,
                original_security=original_security,
                used_volume=500,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 23_000 * 500
        )
        assert visitor.security_performance.sold_volume_since_first_action == 500
        assert visitor.security_performance.total_spent_since_first_action == 1_000 * (
            20_000 + 23_088
        )

    @pytest.mark.django_db()
    def test_multipleActionExistsForStockRight_visitAllActions_correcttlyCalculated2(
        self, single_portfolio, stock_right_security_with_original_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            target_datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        )
        visitor = StockRightPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        original_security = get_original_security_of_a_stock_right(
            stock_right_security_with_original_security
        )
        actions = [
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                deposit_price=23_088,
                deposit_volume=1_000,
                total_paid_amount=1_000 * 15_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
                issuance_nav_per_unit=1,
            ),
            DeniedStockRightUsage.objects.create_manual(
                portfolio=single_portfolio,
                stock_right_security=stock_right_security_with_original_security,
                original_security=original_security,
                used_volume=100,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
            StockRightUsage.objects.create_manual(
                portfolio=single_portfolio,
                stock_right_security=stock_right_security_with_original_security,
                original_security=original_security,
                used_volume=500,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            StockRightDismissal.objects.create_manual(
                portfolio=single_portfolio,
                stock_right_security=stock_right_security_with_original_security,
                dismissed_volume=400,
                total_receivable_amount=10_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
            ),
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=23_000,
                volume=350,
                total_value=22_950 * 350,
                datetime=datetime.datetime(2023, 1, 9, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000 * 0.65
        assert visitor.security_performance.sold_volume == 350
        assert visitor.security_performance.sold_value == 22_950 * 350
        assert (
            visitor.security_performance.sold_value_since_first_action == 22_950 * 350
        )
        assert visitor.security_performance.sold_volume_since_first_action == 350
        assert visitor.security_performance.total_spent_since_first_action == 1_000 * (
            20_000 + 15_000
        )

    @pytest.mark.django_db()
    def test_buyAndCostAmendmentExistForStockRight_visitAllActions_correcttlyCalculated(
        self, single_portfolio, stock_right_security_with_original_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            target_datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        )
        visitor = StockRightPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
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
    def test_buyAndCostAmendmentWithNegativeValueExistForStockRight_visitAllActions_correcttlyCalculated(
        self, single_portfolio, stock_right_security_with_original_security
    ):
        security_performance = SecurityPerformance(
            security_with_trade_market=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            target_datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        )
        visitor = StockRightPerformanceActionVisitor(
            {'portfolio': single_portfolio}, security_performance=security_performance
        )
        actions = []
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=stock_right_security_with_original_security,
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

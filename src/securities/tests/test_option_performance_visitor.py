import datetime

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.models.option_details import OptionTypeChoices
from securities.security_performance import SecurityPerformance
from securities.visitors import (
    OptionPerformanceActionVisitor,
)


class TestOptionPerformanceVisitor:
    @pytest.mark.django_db()
    def test_multipleActionExistsForOption_visitAllActions_correcttlyCalculated(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = call_security_1100.option_detail.underlying_asset
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=23_088,
                volume=1_000,
                total_value=1_000 * 23_088,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            SecurityWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                withdrawal_price=23_000,
                withdrawal_volume=500,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
                redemption_nav_per_unit=1,
            ),
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=500,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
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
    def test_multipleActionExistsForOption_visitAllActions_correcttlyCalculated2(
        self, single_portfolio, put_security_900
    ):
        performance = SecurityPerformance(
            security_with_trade_market=put_security_900,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = put_security_900.option_detail.underlying_asset
        actions = [
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                deposit_price=23_088,
                deposit_volume=1_000,
                total_paid_amount=1_000 * 15_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
                issuance_nav_per_unit=1,
            ),
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                volume=100,
                inoperative_price=20_088,
                total_value=1_00 * 20_000,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                deposit_volume=100,
                deposit_price=21_000,
                total_paid_amount=100 * 10_000,
                issuance_nav_per_unit=1,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            OptionSettlement.objects.create_manual(
                security=put_security_900,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=500,
                physical_settlement_volume=500,
                option_type=OptionTypeChoices.PUT,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 0
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 100 * 20_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 100
        assert visitor.security_performance.total_spent_since_first_action == 1000 * (
            1_000 + 15_000
        )

    @pytest.mark.django_db()
    def test_multipleActionExistsForOption_visitAllActions_correcttlyCalculated3(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = call_security_1100.option_detail.underlying_asset
        actions = [
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=23_088,
                volume=1_000,
                total_value=1_000 * 23_088,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                deposit_price=23_000,
                deposit_volume=500,
                total_paid_amount=100 * 10_000,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
                issuance_nav_per_unit=1,
            ),
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=500,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 6, 12, 0, 0),
            ),
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000 * -1
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert visitor.security_performance.sold_value_since_first_action == (
            1_000 * 23_088
        ) + (1_000 * 20_000)
        assert visitor.security_performance.sold_volume_since_first_action == 2000
        assert (
            visitor.security_performance.total_spent_since_first_action == 100 * 10_000
        )

    @pytest.mark.django_db()
    def test_multipleActionExistsForOptionThatChangePositionSide_visitAllActions_correcttlyCalculated(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        actions = [
            SecurityDeposit.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                deposit_price=23_000,
                deposit_volume=500,
                total_paid_amount=100 * 10_000,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
                issuance_nav_per_unit=1,
            ),
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 1_000 * 20_000 * -1 * 0.5
        assert visitor.security_performance.sold_volume == 500
        assert visitor.security_performance.sold_value == 1_000 * 20_000 * 0.5
        assert (
            visitor.security_performance.sold_value_since_first_action == 1_000 * 20_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 1_000
        assert (
            visitor.security_performance.total_spent_since_first_action == 100 * 10_000
        )

    @pytest.mark.django_db()
    def test_multipleActionExistsForOptionThatChangePositionSide_visitAllActions_correcttlyCalculated2(
        self, single_portfolio, put_security_900
    ):
        performance = SecurityPerformance(
            security_with_trade_market=put_security_900,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        actions = [
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=20_000,
                volume=3_000,
                total_value=3_000 * 30_000,
                datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.cost == 3_000 * 30_000 * 2 / 3
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 1_000 * 20_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 1_000
        assert (
            visitor.security_performance.total_spent_since_first_action
            == 3_000 * 30_000
        )

    @pytest.mark.django_db()
    def test_saleAndPartialBuyExistForOption_visitAllActions_shortPositionCostReducedProportionally(
        self, single_portfolio, put_security_900
    ):
        performance = SecurityPerformance(
            security_with_trade_market=put_security_900,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        actions = [
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=20_000,
                volume=1_000,
                total_value=1_000 * 20_000,
                datetime=datetime.datetime(2023, 1, 7, 12, 0, 0),
            ),
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=30_000,
                volume=400,
                total_value=400 * 30_000,
                datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.total_volume == -600
        assert visitor.security_performance.total_tradable_volume == -600
        assert visitor.security_performance.cost == -1_000 * 20_000 * 0.6
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0
        assert (
            visitor.security_performance.sold_value_since_first_action == 1_000 * 20_000
        )
        assert visitor.security_performance.sold_volume_since_first_action == 1_000
        assert (
            visitor.security_performance.total_spent_since_first_action == 400 * 30_000
        )

    @pytest.mark.django_db()
    def test_buyAndCostAmendmentExistForAnOptionSecurity_visitAllActions_correcttlyCalculated(
        self, single_portfolio, put_security_900
    ):
        performance = SecurityPerformance(
            security_with_trade_market=put_security_900,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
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
    def test_buyAndCostAmendmentWithNegativeValueExistForAnOptionSecurity_visitAllActions_correcttlyCalculated(
        self, single_portfolio, put_security_900
    ):
        performance = SecurityPerformance(
            security_with_trade_market=put_security_900,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
                inoperative_price=23_000,
                volume=1_000,
                total_value=1_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            CostAmendment.objects.create_manual(
                portfolio=single_portfolio,
                security=put_security_900,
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

    @pytest.mark.django_db()
    def test_buyAndPartialSettlementWithDefaultedVolume_visitAllActions_costReducedProportionally(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = call_security_1100.option_detail.underlying_asset
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=23_000,
                volume=2_000,
                total_value=2_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=500,
                defaulted_volume=500,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.total_volume == 1_000
        assert visitor.security_performance.cost == 2_000 * 23_000 * 0.5

    @pytest.mark.django_db()
    def test_buyAndFullSettlementWithDefaultedVolume_visitAllActions_positionClosed(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = call_security_1100.option_detail.underlying_asset
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=23_000,
                volume=2_000,
                total_value=2_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=1_000,
                defaulted_volume=1_000,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.total_volume == 0
        assert visitor.security_performance.cost == 0
        assert visitor.security_performance.sold_volume == 0
        assert visitor.security_performance.sold_value == 0

    @pytest.mark.django_db()
    def test_buyAndOnlyDefaultedSettlement_visitAllActions_optionVolumeReducedWithNoUnderlyingChange(
        self, single_portfolio, call_security_1100
    ):
        performance = SecurityPerformance(
            security_with_trade_market=call_security_1100,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
        )
        visitor = OptionPerformanceActionVisitor(
            {'portfolio': single_portfolio},
            security_performance=performance,
        )
        underlying_asset = call_security_1100.option_detail.underlying_asset
        actions = [
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=call_security_1100,
                inoperative_price=23_000,
                volume=2_000,
                total_value=2_000 * 23_000,
                datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            ),
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=underlying_asset,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=0,
                defaulted_volume=1_000,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 5, 12, 0, 0),
            ),
        ]

        for action in actions:
            action.accept(visitor)

        assert visitor.security_performance.total_volume == 1_000
        assert visitor.security_performance.cost == 2_000 * 23_000 * 0.5

import datetime
from unittest import mock

import pytest
import pytz

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.withdrawals.models import Withdrawal
from portfolios.calculation_contexts.filtered_context import (
    FilteredCalculationContext,
)
from receivables.models import Receivable


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    lambda self, x, y: 100,
)
class TestFilteredCalculationContext:
    @pytest.mark.django_db()
    def test_portfolioManagerProvided_contextCreated_assertionRaised(
        self,
        user,
    ):
        with pytest.raises(
            AssertionError,
            match='Filtered CalculationContext requires a portfolio object',
        ):
            FilteredCalculationContext(
                target_datetime=datetime.datetime(2024, 1, 10, tzinfo=pytz.utc),
                portfolio_manager=user,
                excluded_securities=[],
            )

    @pytest.mark.django_db()
    def test_excludedStockActionsExist_cashFlowActionsAccessed_relatedActionsRemovedAndTradesReplaced(
        self,
        single_portfolio,
        determined_security,
        securities,
    ):
        target_datetime = datetime.datetime(2024, 1, 10, 12, 0, 0, tzinfo=pytz.utc)
        included_security = securities[0]

        base_deposit = Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 10, 0, 0, tzinfo=pytz.utc),
            issuance_nav_per_unit=1_000,
            issued_units=1_000,
        )
        included_security_deposit = SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=included_security,
            deposit_price=100,
            deposit_volume=10,
            total_paid_amount=1_000,
            issuance_nav_per_unit=100,
            datetime=datetime.datetime(2024, 1, 2, 9, 0, 0, tzinfo=pytz.utc),
        )
        excluded_security_deposit = SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            deposit_price=100,
            deposit_volume=20,
            total_paid_amount=2_000,
            issuance_nav_per_unit=100,
            datetime=datetime.datetime(2024, 1, 2, 9, 30, 0, tzinfo=pytz.utc),
        )
        excluded_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=30,
            inoperative_price=100,
            total_value=3_000,
            datetime=datetime.datetime(2024, 1, 3, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_sale = Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=120,
            total_value=1_200,
            datetime=datetime.datetime(2024, 1, 4, 10, 0, 0, tzinfo=pytz.utc),
        )
        included_withdrawal = Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1_000,
            redeemed_units=5,
            datetime=datetime.datetime(2024, 1, 5, 10, 0, 0, tzinfo=pytz.utc),
        )

        context = FilteredCalculationContext(
            portfolio=single_portfolio,
            target_datetime=target_datetime,
            excluded_securities=[determined_security],
        )

        cash_flow_actions = context.cash_flow_actions

        assert [item.datetime for item in cash_flow_actions] == [
            base_deposit.datetime,
            included_security_deposit.datetime,
            excluded_buy.datetime,
            excluded_sale.datetime,
            included_withdrawal.datetime,
        ]
        assert [item.id for item in cash_flow_actions] == [
            base_deposit.id,
            included_security_deposit.id,
            None,
            None,
            included_withdrawal.id,
        ]
        assert [item.action_type for item in cash_flow_actions] == [
            base_deposit.action_type,
            included_security_deposit.action_type,
            ActionTypeChoice.WITHDRAWAL,
            ActionTypeChoice.DEPOSIT,
            included_withdrawal.action_type,
        ]
        assert excluded_security_deposit.id not in [
            item.id for item in cash_flow_actions
        ]
        assert cash_flow_actions[2].get_net_cash_flow() == -excluded_buy.total_value
        assert cash_flow_actions[3].get_net_cash_flow() == excluded_sale.total_value

    @pytest.mark.django_db()
    def test_excludedStockTradesExist_balanceAndUnitChangesAccessed_persistedTradeChangesReplacedWithWhatIfCashflows(
        self,
        single_portfolio,
        determined_security,
    ):
        target_datetime = datetime.datetime(2024, 1, 10, 12, 0, 0, tzinfo=pytz.utc)
        base_deposit = Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 10, 0, 0, tzinfo=pytz.utc),
            issuance_nav_per_unit=1_000,
            issued_units=1_000,
        )
        excluded_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=30,
            inoperative_price=100,
            total_value=3_000,
            datetime=datetime.datetime(2024, 1, 3, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_sale = Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=120,
            total_value=1_200,
            datetime=datetime.datetime(2024, 1, 4, 10, 0, 0, tzinfo=pytz.utc),
        )

        context = FilteredCalculationContext(
            portfolio=single_portfolio,
            target_datetime=target_datetime,
            excluded_securities=[determined_security],
        )

        balance_changes = context.balance_changes
        unit_changes = context.unit_changes

        assert [item.datetime for item in balance_changes] == [
            base_deposit.datetime,
            excluded_buy.datetime,
            excluded_sale.datetime,
        ]
        assert [item.change_amount for item in balance_changes] == [
            base_deposit.get_net_cash_flow(),
            -excluded_buy.total_value,
            excluded_sale.total_value,
        ]
        assert [item.action_id for item in balance_changes] == [
            base_deposit.id,
            None,
            None,
        ]

        assert [item.datetime for item in unit_changes] == [
            base_deposit.datetime,
            excluded_buy.datetime,
            excluded_sale.datetime,
        ]
        assert [item.volume_change for item in unit_changes] == [
            base_deposit.issued_units,
            -excluded_buy.total_value,
            1,
        ]
        assert [item.action_id for item in unit_changes] == [
            base_deposit.id,
            None,
            None,
        ]

    @pytest.mark.django_db()
    def test_cashFlowIntervalsAccessed_contextReturnsPregroupedIntervals(
        self,
        single_portfolio,
        securities,
    ):
        target_datetime = datetime.datetime(2024, 1, 3, 16, 0, 0, tzinfo=pytz.utc)
        stock = securities[0]
        deposit = Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 10, 0, 0, tzinfo=pytz.utc),
            issuance_nav_per_unit=1_000,
            issued_units=1_000,
        )
        withdrawal = Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1_000,
            redeemed_units=5,
            datetime=datetime.datetime(2024, 1, 2, 9, 0, 0, tzinfo=pytz.utc),
        )
        security_deposit = SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=stock,
            deposit_price=100,
            deposit_volume=10,
            total_paid_amount=1_000,
            issuance_nav_per_unit=100,
            datetime=datetime.datetime(2024, 1, 2, 15, 0, 0, tzinfo=pytz.utc),
        )
        context = FilteredCalculationContext(
            portfolio=single_portfolio,
            target_datetime=target_datetime,
            excluded_securities=[],
        )

        datetime_intervals = context.get_datetime_accurate_cash_flow_intervals(
            start_datetime=datetime.datetime(2024, 1, 1, 9, 0, 0, tzinfo=pytz.utc),
            target_datetime=target_datetime,
            nav_calculator=mock.Mock(),
        )
        date_intervals = context.get_date_accurate_cash_flow_intervals(
            start_date=datetime.date(2024, 1, 1),
            target_date=target_datetime.date(),
            nav_calculator=mock.Mock(),
        )

        assert [
            (interval.start_datetime, interval.end_datetime, interval.net_cash_flow)
            for interval in datetime_intervals
        ] == [
            (
                datetime.datetime(2024, 1, 1, 9, 0, 0, tzinfo=pytz.utc),
                deposit.datetime,
                deposit.get_net_cash_flow(),
            ),
            (
                deposit.datetime,
                withdrawal.datetime,
                withdrawal.get_net_cash_flow(),
            ),
            (
                withdrawal.datetime,
                security_deposit.datetime,
                security_deposit.get_net_cash_flow(),
            ),
            (
                security_deposit.datetime,
                target_datetime,
                0,
            ),
        ]
        assert [
            (interval.start_date, interval.end_date, interval.net_cash_flow)
            for interval in date_intervals
        ] == [
            (
                datetime.date(2024, 1, 1),
                datetime.date(2024, 1, 2),
                withdrawal.get_net_cash_flow() + security_deposit.get_net_cash_flow(),
            ),
            (
                datetime.date(2024, 1, 2),
                datetime.date(2024, 1, 3),
                0,
            ),
        ]

    @pytest.mark.django_db()
    def test_excludedMixedSecurityTypesExist_relatedCollectionsAccessed_onlyIncludedDataReturned(
        self,
        single_portfolio,
        determined_security,
        put_security_900,
        stock_right_security_with_original_security,
        securities,
    ):
        target_datetime = datetime.datetime(2024, 1, 10, 12, 0, 0, tzinfo=pytz.utc)
        included_security = securities[0]

        excluded_stock_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=30,
            inoperative_price=100,
            total_value=3_000,
            datetime=datetime.datetime(2024, 1, 2, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_stock_sale = Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=120,
            total_value=1_200,
            datetime=datetime.datetime(2024, 1, 3, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_option_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=5,
            inoperative_price=10,
            total_value=50,
            datetime=datetime.datetime(2024, 1, 4, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_stock_right_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            volume=7,
            inoperative_price=15,
            total_value=105,
            datetime=datetime.datetime(2024, 1, 5, 10, 0, 0, tzinfo=pytz.utc),
        )
        included_stock_buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=included_security,
            volume=20,
            inoperative_price=100,
            total_value=2_000,
            datetime=datetime.datetime(2024, 1, 6, 10, 0, 0, tzinfo=pytz.utc),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=included_security,
            volume=5,
            inoperative_price=110,
            total_value=550,
            datetime=datetime.datetime(2024, 1, 7, 10, 0, 0, tzinfo=pytz.utc),
        )
        excluded_dps = DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            dividend_per_share=20,
            share_count=10,
            datetime=datetime.datetime(2024, 1, 8, 10, 0, 0, tzinfo=pytz.utc),
        )
        included_dps = DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=included_security,
            dividend_per_share=15,
            share_count=4,
            datetime=datetime.datetime(2024, 1, 9, 10, 0, 0, tzinfo=pytz.utc),
        )

        context = FilteredCalculationContext(
            portfolio=single_portfolio,
            target_datetime=target_datetime,
            excluded_securities=[
                determined_security,
                put_security_900,
                stock_right_security_with_original_security,
            ],
        )

        excluded_action_ids = context._excluded_actions_id_set
        receivable_ids = {item.id for item in context.receivables}
        owned_security_ids = {item.id for item in context.owned_securities}
        stock_change_security_ids = {
            item.security_id for item in context.stocks_security_changes
        }
        derivative_change_security_ids = {
            item.security_id for item in context.derivative_security_changes
        }
        derivative_action_ids = {item.id for item in context.derivative_actions}
        security_sales_dict_keys = set(context.security_sales_dict.keys())

        assert excluded_stock_buy.id in excluded_action_ids
        assert excluded_stock_sale.id in excluded_action_ids
        assert excluded_option_buy.id in excluded_action_ids
        assert excluded_stock_right_buy.id in excluded_action_ids
        assert excluded_dps.id in excluded_action_ids
        assert included_stock_buy.id not in excluded_action_ids

        assert receivable_ids == {
            Receivable.objects.get(causal_action=included_dps).id,
        }
        assert owned_security_ids == {included_security.id}
        assert stock_change_security_ids == {included_security.id}
        assert derivative_change_security_ids == set()
        assert derivative_action_ids == set()
        assert security_sales_dict_keys == {included_security.id}

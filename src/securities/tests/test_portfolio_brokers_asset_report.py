import datetime

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.deposits.models import Deposit
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from securities.models.option_details import OptionTypeChoices
from securities.reports.brokers_assets.security_per_broker import (
    SecurityPerBrokerReport,
)


class TestPortfolioBrokerAssetReport:
    @pytest.mark.django_db()
    def test_portfolioWithBrokerActions_calculate_brokerBalancesAndSecurityVolumesReturned(
        self,
        single_portfolio,
        brokers,
        securities,
    ):
        # Broker 1 Actions :
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            issued_units=100,
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=30,
            inoperative_price=100,
            total_value=3_000,
            security=securities[0],
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=5,
            inoperative_price=140,
            total_value=700,
            security=securities[0],
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 12, 0, 0)),
        )

        # Broker 2 Actions:

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100000,
            issued_units=1,
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=10,
            inoperative_price=100,
            total_value=1_000,
            security=securities[0],
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
        )

        securities_per_broker = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2026, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert len(securities_per_broker) == 2

        first_broker = securities_per_broker[0]
        assert first_broker.broker == brokers[0]
        assert first_broker.remaining_balance == 10_000 - 3_000 + 700
        assert len(first_broker.securities) == 1
        first_broker_security = first_broker.securities[securities[0].id]
        assert first_broker_security.security.enigma_id == securities[0].enigma_id
        assert first_broker_security.total_volume == 25
        assert first_broker_security.total_tradable_volume == 25
        assert first_broker_security.total_non_tradable_volume == 0

        second_broker = securities_per_broker[1]
        assert second_broker.broker == brokers[1]
        assert second_broker.remaining_balance == -1_000 + 100_000
        second_broker_security = second_broker.securities[securities[0].id]
        assert second_broker_security.security.enigma_id == securities[0].enigma_id
        assert second_broker_security.total_volume == 10

    @pytest.mark.django_db()
    def test_underwriteConversionExistsInPortfolio_calculate_securityDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        first_broker_deposit_and_buy,
        second_broker_deposit_and_buy,
        determined_security,
        securities,
    ):
        UnderwriteConversion.objects.create_manual(
            underwrite_security=determined_security,
            portfolio=single_portfolio,
            underlying_asset=securities[0],
            datetime=datetime.datetime(2027, 1, 1, 0, 0),
            volume=3500,
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert len(brokers_data) == 2
        # Broker 1:
        assert len(brokers_data[0].securities) == 1
        first_broker_security = brokers_data[0].securities[securities[0].id]
        assert first_broker_security.total_volume == 3000
        assert first_broker_security.security.name == securities[0].name

        # Broker 2:
        assert len(brokers_data[1].securities) == 1
        second_broker_security = brokers_data[1].securities[securities[0].id]
        assert second_broker_security.total_volume == 500
        assert second_broker_security.security.name == securities[0].name

    @pytest.mark.django_db()
    def test_bonusSharesExistInPortfolio_calculate_bonusSharesDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        first_broker_deposit_and_buy,
        second_broker_deposit_and_buy,
        determined_security,
        stock_right_security_with_original_security,
        snapshot,
    ):
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            owned_shares_count_before_raise=3500,
            outsiders_equity_amount=0,
            retained_earnings_amount=100_000,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_stockRightsExistInPortfolio_calculate_stockRightsDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        first_broker_deposit_and_buy,
        second_broker_deposit_and_buy,
        determined_security,
        stock_right_security_with_original_security,
        snapshot,
    ):
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            owned_shares_count_before_raise=3500,
            outsiders_equity_amount=100_000,
            retained_earnings_amount=0,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_stockRightUsageExistsInPortfolio_calculate_usageDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        first_broker_deposit_and_buy,
        second_broker_deposit_and_buy,
        determined_security,
        stock_right_security_with_original_security,
        snapshot,
    ):
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            owned_shares_count_before_raise=3500,
            outsiders_equity_amount=100_000,
            retained_earnings_amount=0,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )
        StockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=3500,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 13, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_securityDepositExistsInPortfolio_calculate_securityAddedToSecurityPerBrokerCorrectlyAmongBrokers(
        self,
        single_portfolio,
        brokers,
        determined_security,
        snapshot,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            deposit_volume=400,
            deposit_price=100,
            total_paid_amount=40_000,
            net_cash_flow=40_000,
            issuance_nav_per_unit=100,
            is_tradable=False,
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            deposit_volume=400,
            deposit_price=100,
            total_paid_amount=40_000,
            net_cash_flow=40_000,
            issuance_nav_per_unit=100,
            is_tradable=True,
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_securityWithdrawalExistsInPortfolio_calculate_securityRemovedFromActionBroker(
        self,
        single_portfolio,
        first_broker_deposit_and_buy,
        second_broker_deposit_and_buy,
        brokers,
        determined_security,
        snapshot,
    ):
        SecurityWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            withdrawal_volume=1200,
            withdrawal_price=100,
            redemption_nav_per_unit=100,
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_physicalCallOptionSettlementExists_calculate_securityDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        brokers,
        buy_call_option,
        call_security_1100,
        snapshot,
    ):
        underlying_asset = call_security_1100.option_detail.underlying_asset

        OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=underlying_asset,
            strike_price=1100,
            contract_size=1000,
            underlying_asset_price=1300,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=15,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_cashPutOptionSettlementExists_calculate_securityDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        brokers,
        put_security_900,
        buy_put_option,
        snapshot,
    ):
        underlying_asset = put_security_900.option_detail.underlying_asset

        OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=underlying_asset,
            strike_price=900,
            contract_size=1000,
            underlying_asset_price=700,
            dismissed_volume=0,
            cash_settlement_volume=20,
            physical_settlement_volume=0,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    @pytest.mark.django_db()
    def test_defaultedAndDismissedOptionSettlementExists_calculate_securityDistributedCorrectlyAmongBrokers(
        self,
        single_portfolio,
        brokers,
        call_security_1100,
        buy_call_option,
        snapshot,
    ):
        underlying_asset = call_security_1100.option_detail.underlying_asset

        OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=underlying_asset,
            strike_price=1100,
            contract_size=1000,
            underlying_asset_price=1300,
            dismissed_volume=5,
            cash_settlement_volume=0,
            physical_settlement_volume=0,
            defaulted_volume=10,
            settlement_commission_amount=-1_500,
            defaulted_penalty_amount=-500,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=timezone.make_aware(datetime.datetime(2027, 1, 1, 12, 0, 0)),
        )

        brokers_data = SecurityPerBrokerReport(
            portfolio=single_portfolio,
            target_datetime=timezone.make_aware(
                datetime.datetime(2027, 1, 1, 15, 0, 0)
            ),
        ).get_report()

        assert self._take_snapshot_of_calculated_data(brokers_data) == snapshot

    def _take_snapshot_of_calculated_data(self, brokers_data):
        return [
            {
                'broker': broker_data.broker.name,
                'remaining_balance': broker_data.remaining_balance,
                'securities': [
                    {
                        'name': security.security.name,
                        'symbol': security.security.symbol,
                        'total_volume': security.total_volume,
                        'total_tradable_volume': security.total_tradable_volume,
                        'total_non_tradable_volume': security.total_non_tradable_volume,
                    }
                    for security in sorted(
                        broker_data.securities.values(),
                        key=lambda security_entry: security_entry.security.symbol,
                    )
                ],
            }
            for broker_data in brokers_data
        ]

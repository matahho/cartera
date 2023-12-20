import datetime

import pytest
from model_bakery import baker

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from portfolios.portfolio_analyzer import PortfolioAnalyzer


class TestPortfolioAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioWithBalanceChanges_checkIfBalanceIsCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=10_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'balance.BalanceChange',
            change_amount=-5_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'balance.BalanceChange',
            change_amount=-1_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.balance == 4_000_000

    @pytest.mark.django_db()
    def test_portfolioWithOverallMinusBalanceChanges_checkIfBalanceIsCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=10_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'balance.BalanceChange',
            change_amount=-5_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'balance.BalanceChange',
            change_amount=-15_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.balance == -10_000_000

    @pytest.mark.django_db()
    def test_portfolioWithUnitsChanges_checkIfUnitsAreCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'units.UnitsChange',
            volume_change=10,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'units.UnitsChange',
            volume_change=-5,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'units.UnitsChange',
            volume_change=-1,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == 4

    @pytest.mark.django_db()
    def test_portfolioWithTotalNegativeUnitsChanges_checkIfUnitsAreCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'units.UnitsChange',
            volume_change=10,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'units.UnitsChange',
            volume_change=-5,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'units.UnitsChange',
            volume_change=-10,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == -5

    @pytest.mark.django_db()
    def test_portfolioWithReceivableChanges_checkIfReceivablesAreCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=10_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=-5_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=1_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.receivables_total_value == 6_000_000

    @pytest.mark.django_db()
    def test_portfolioWithTotalNegativeReceivableChanges_checkIfReceivablesAreCalculatedCorrectly_allOK(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=10_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=-15_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=1_000_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.receivables_total_value == -4_000_000

    @pytest.mark.django_db()
    def test_portfolioWithSecurityAggregations_checkIfSecuritiesValueIsCalculatedCorrectly_allOK(
        self, single_portfolio, securities, dummy_action
    ):
        baker.make(
            'securities.SecurityAggregation',
            total_tradable_volume=100,
            total_non_tradable_volume=200,
            portfolio=single_portfolio,
            security=securities[0],
        )
        baker.make(
            'securities.SecurityAggregation',
            total_tradable_volume=300,
            total_non_tradable_volume=200,
            portfolio=single_portfolio,
            security=securities[1],
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.value_of_securities == 80_000

    @pytest.mark.django_db()
    def test_portfolioWithAllChanges_checkNAVandAUMisCalculatedCorrectly_allOK(
        self, single_portfolio, securities, dummy_action
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=100_000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        baker.make(
            'units.UnitsChange',
            volume_change=1000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.nav_per_unit == 100
        assert analyzer.total_nav == 100_000
        assert analyzer.aum == 100_000

        baker.make(
            'balance.BalanceChange',
            change_amount=-100_000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        security_aggregation = baker.make(
            'securities.SecurityAggregation',
            total_tradable_volume=1_000,
            total_non_tradable_volume=0,
            portfolio=single_portfolio,
            security=securities[1],
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.nav_per_unit == 100
        assert analyzer.total_nav == 100_000
        assert analyzer.aum == 100_000

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=50_000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        security_aggregation.total_tradable_volume = 500
        security_aggregation.save()
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.nav_per_unit == 100
        assert analyzer.total_nav == 100_000
        assert analyzer.aum == 100_000

    @pytest.mark.django_db()
    def test_portfolioWithWithdrawalAndDepositActions_checkUnitsAndNAVCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        deposit = baker.make(
            Deposit,
            datetime=datetime.datetime.now(),
            issuance_nav_per_unit=150_000,
            issued_units=300,
            portfolio=single_portfolio,
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == deposit.issued_units
        assert (
            analyzer.total_nav == deposit.issued_units * deposit.issuance_nav_per_unit
        )
        assert analyzer.nav_per_unit == analyzer.total_nav / deposit.issued_units
        assert analyzer.aum == 45_000_000

        withdrawal = baker.make(
            Withdrawal,
            datetime=datetime.datetime.now(),
            redemption_nav_per_unit=100_000,
            redeemed_units=200,
            portfolio=single_portfolio,
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == deposit.issued_units - withdrawal.redeemed_units
        assert (
            analyzer.total_nav
            == deposit.issued_units * deposit.issuance_nav_per_unit
            - withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit
        )
        assert analyzer.nav_per_unit == analyzer.total_nav / (
            deposit.issued_units - withdrawal.redeemed_units
        )
        assert analyzer.aum == 25_000_000

    @pytest.mark.django_db()
    def test_portfolioWithOverallMinusBalanceChanges_getAUMAndNAV_AUMIsGreaterThanNAV(
        self, single_portfolio, dummy_action
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=10_000_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            action=dummy_action,
        )

        baker.make(
            'balance.BalanceChange',
            change_amount=-5_000_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 30, 0),
            action=dummy_action,
        )
        baker.make(
            'balance.BalanceChange',
            change_amount=-15_000_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=100_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
            action=dummy_action,
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.aum == 10_000_000
        assert analyzer.total_nav == 0

import datetime
from unittest import mock

import pytest
from model_bakery import baker

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from portfolios.portfolio_analyzer import PortfolioAnalyzer
from portfolios.models import PortfolioStatistics


class TestPortfolioAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioWithNoAction_portfolioAnalyzed_noExceptionRaised(
        self, single_portfolio
    ):
        p = PortfolioAnalyzer(single_portfolio)
        assert p.aum == 0
        assert p.total_nav == 0
        assert p.nav_per_unit == 0
        assert p.balance == 0
        assert p.units == 0
        assert p.receivables_total_value == 0
        assert p.value_of_securities == 0
        assert p.twrr == 0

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

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr1(self, mocked_timezone, single_portfolio):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
            units=10,
            nav_per_unit=100,
            aum=100 * 10,
            return_rate=0,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 2, 12, 0, 0).date(),
            units=9,
            nav_per_unit=110,
            aum=9 * 110,
            return_rate=0.1,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=120,
            redeemed_units=2,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 3, 12, 0, 0).date(),
            units=7,
            nav_per_unit=120,
            aum=120 * 7,
            return_rate=0.2,
        )
        p = PortfolioAnalyzer(single_portfolio)
        assert p.twrr == pytest.approx(0.2, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr2(self, mocked_timezone, single_portfolio):
        mocked_timezone.return_value = datetime.datetime(2023, 2, 5, 12, 0, 0)
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=15613.5,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
            units=10,
            nav_per_unit=15613.5,
            aum=15613.5 * 10,
            return_rate=0,
        )
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=16641.5,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 8, 12, 0, 0).date(),
            units=20,
            nav_per_unit=18526.85,
            aum=20 * 18526.85,
            return_rate=0.18,
        )
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=15152,
            issued_units=1,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
            units=21,
            nav_per_unit=22817,
            aum=21 * 22817,
            return_rate=0.18,
        )
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=23443.2,
            issued_units=10,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 2, 5, 12, 0, 0).date(),
            units=31,
            nav_per_unit=21037,
            aum=31 * 21037,
            return_rate=0.18,
        )

        p = PortfolioAnalyzer(single_portfolio)
        assert p.twrr == pytest.approx(0.43, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr3(self, mocked_timezone, single_portfolio):
        mocked_timezone.return_value = datetime.datetime(2023, 2, 5, 12, 0, 0)
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=3516,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
            units=3516,
            nav_per_unit=1,
            aum=3516 * 1,
            return_rate=0,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1.6589,
            redeemed_units=2756,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 8, 12, 0, 0).date(),
            units=760,
            nav_per_unit=1.6589,
            aum=760 * 1.6589,
            return_rate=0.65,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=5.7157,
            redeemed_units=739,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
            units=21,
            nav_per_unit=5.7157,
            aum=21 * 5.7157,
            return_rate=4.71,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=8.09,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 2, 5, 12, 0, 0).date(),
            units=20,
            nav_per_unit=8.09,
            aum=20 * 8.09,
            return_rate=7.09,
        )

        p = PortfolioAnalyzer(single_portfolio)
        assert p.twrr == pytest.approx(7, abs=1e-01)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr4(self, mocked_timezone, single_portfolio):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 20, 12, 0, 0)
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=115389,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
            units=115389,
            nav_per_unit=1,
            aum=115389 * 1,
            return_rate=0,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=4.022,
            redeemed_units=112382,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 10, 12, 0, 0).date(),
            units=3007,
            nav_per_unit=4.022,
            aum=3007 * 4.022,
            return_rate=4.022,
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
            units=3007,
            nav_per_unit=6.12,
            aum=3007 * 6.12,
            return_rate=6.12,
        )
        p = PortfolioAnalyzer(single_portfolio)
        assert p.twrr == pytest.approx(5.12, abs=1e-2)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr5(self, mocked_timezone, single_portfolio):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 29, 12, 0, 0)
        Deposit.objects.create(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
            units=233518,
            nav_per_unit=1,
            aum=233518 * 1,
            return_rate=0,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 10, 12, 0, 0).date(),
            units=216737,
            nav_per_unit=0.5959,
            aum=216737 * 0.5959,
            return_rate=-0.41,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
            units=144099,
            nav_per_unit=0.2923,
            aum=144099 * 0.2923,
            return_rate=-0.71,
        )
        Withdrawal.objects.create(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2023, 1, 29, 12, 0, 0),
        )
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.datetime(2023, 1, 29, 12, 0, 0).date(),
            units=8456,
            nav_per_unit=0.2628,
            aum=8456 * 0.2628,
            return_rate=-0.74,
        )

        p = PortfolioAnalyzer(single_portfolio)
        assert p.twrr == pytest.approx(-0.73, abs=1e-02)

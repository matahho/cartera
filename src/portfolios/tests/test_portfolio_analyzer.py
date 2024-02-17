import datetime
from unittest import mock

import pytest
from model_bakery import baker

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer


def mocked_start_date(self):
    return datetime.date(2023, 1, 1)


@mock.patch(
    'portfolios.nav_calculator.get_price_of_security_for_a_date', lambda x, y: 100
)
class TestPortfolioAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioWithNoAction_portfolioAnalyzed_noExceptionRaised(
        self, single_portfolio
    ):
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        assert p.nav_calculator.aum == 0
        assert p.nav_calculator.total_nav == 0
        assert p.nav_calculator.nav_per_unit == 1000
        assert p.nav_calculator.balance == 0
        assert p.nav_calculator.units == 0
        assert p.nav_calculator.receivables_total_value == 0
        assert p.nav_calculator.value_of_securities == 0
        assert p.twrr is None
        assert p.mwrr is None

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.balance == 4_000_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.balance == -10_000_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.units == 4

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.units == -5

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.receivables_total_value == 6_000_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.receivables_total_value == -4_000_000

    @pytest.mark.django_db()
    def test_portfolioWithSecurities_checkIfSecuritiesValueIsCalculatedCorrectly_allOK(
        self, single_portfolio, securities, dummy_action
    ):
        baker.make(
            'securities.SecurityChange',
            volume_change=100,
            portfolio=single_portfolio,
            security=securities[0],
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=200,
            is_tradable=False,
            portfolio=single_portfolio,
            security=securities[0],
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=300,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=200,
            is_tradable=False,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.value_of_securities == 80_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.nav_per_unit == 100
        assert analyzer.nav_calculator.total_nav == 100_000
        assert analyzer.nav_calculator.aum == 100_000

        baker.make(
            'balance.BalanceChange',
            change_amount=-100_000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=1_000,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.nav_per_unit == 100
        assert analyzer.nav_calculator.total_nav == 100_000
        assert analyzer.nav_calculator.aum == 100_000

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=50_000,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=-500,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.nav_per_unit == 100
        assert analyzer.nav_calculator.total_nav == 100_000
        assert analyzer.nav_calculator.aum == 100_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.units == deposit.issued_units
        assert (
            analyzer.nav_calculator.total_nav
            == deposit.issued_units * deposit.issuance_nav_per_unit
        )
        assert (
            analyzer.nav_calculator.nav_per_unit
            == analyzer.nav_calculator.total_nav / deposit.issued_units
        )
        assert analyzer.nav_calculator.aum == 45_000_000

        withdrawal = baker.make(
            Withdrawal,
            datetime=datetime.datetime.now(),
            redemption_nav_per_unit=100_000,
            redeemed_units=200,
            portfolio=single_portfolio,
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert (
            analyzer.nav_calculator.units
            == deposit.issued_units - withdrawal.redeemed_units
        )
        assert (
            analyzer.nav_calculator.total_nav
            == deposit.issued_units * deposit.issuance_nav_per_unit
            - withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit
        )
        assert (
            analyzer.nav_calculator.nav_per_unit
            == analyzer.nav_calculator.total_nav
            / (deposit.issued_units - withdrawal.redeemed_units)
        )
        assert analyzer.nav_calculator.aum == 25_000_000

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
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.aum == 10_000_000
        assert analyzer.nav_calculator.total_nav == 0

    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_twrr1(self, mocked_timezone, single_portfolio, dummy_action):
    #     mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=100,
    #         issued_units=10,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=110,
    #         redeemed_units=1,
    #         datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         action=dummy_action,
    #         total_value_change=100,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=120,
    #         redeemed_units=2,
    #         datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         total_value_change=90,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
    #         action=dummy_action,
    #     )
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == pytest.approx(0.2, abs=1e-02)
    #     assert p.annual_twrr is None
    #
    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_twrr2(self, mocked_timezone, single_portfolio, dummy_action):
    #     mocked_timezone.return_value = datetime.datetime(2023, 2, 5, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=15613.5,
    #         issued_units=10,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=16641.5,
    #         issued_units=10,
    #         datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         portfolio=single_portfolio,
    #         total_value_change=47987,
    #         datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
    #         action=dummy_action
    #     )
    #     # PortfolioStatistics.objects.create(
    #     #     portfolio=single_portfolio,
    #     #     date=datetime.datetime(2023, 1, 8, 12, 0, 0).date(),
    #     #     units=20,
    #     #     nav_per_unit=18526.85,
    #     #     total_nav=20 * 18526.85,
    #     #     aum=20 * 18526.85,
    #     # )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=15152,
    #         issued_units=1,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         action=dummy_action,
    #         portfolio=single_portfolio,
    #         total_value_change=93468.0,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0)
    #     )
    #     # PortfolioStatistics.objects.create(
    #     #     portfolio=single_portfolio,
    #     #     date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
    #     #     units=21,
    #     #     nav_per_unit=22817,
    #     #     total_nav=21 * 22817,
    #     #     aum=21 * 22817,
    #     # )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=23443.2,
    #         issued_units=10,
    #         datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         portfolio=single_portfolio,
    #         action=dummy_action,
    #         total_value_change=-109429.0,
    #         datetime=datetime.datetime(2023, 2, 5, 12, 0, 0)
    #     )
    #     # PortfolioStatistics.objects.create(
    #     #     portfolio=single_portfolio,
    #     #     date=datetime.datetime(2023, 2, 5, 12, 0, 0).date(),
    #     #     units=31,
    #     #     nav_per_unit=21037,
    #     #     total_nav=31 * 21037,
    #     #     aum=31 * 21037,
    #     # )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == pytest.approx(0.43, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_twrr3(self, mocked_timezone, single_portfolio):
    #     mocked_timezone.return_value = datetime.datetime(2023, 2, 5, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=3516,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=3516,
    #         nav_per_unit=1,
    #         total_nav=3516,
    #         aum=3516 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1.6589,
    #         redeemed_units=2756,
    #         datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 8, 12, 0, 0).date(),
    #         units=760,
    #         nav_per_unit=1.6589,
    #         total_nav=760 * 1.6589,
    #         aum=760 * 1.6589,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=5.7157,
    #         redeemed_units=739,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
    #         units=21,
    #         nav_per_unit=5.7157,
    #         total_nav=21 * 5.7157,
    #         aum=21 * 5.7157,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=8.09,
    #         redeemed_units=1,
    #         datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 2, 5, 12, 0, 0).date(),
    #         units=20,
    #         nav_per_unit=8.09,
    #         total_nav=20 * 8.09,
    #         aum=20 * 8.09,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == pytest.approx(7, abs=1e-01)
    #
    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_twrr4(self, mocked_timezone, single_portfolio):
    #     mocked_timezone.return_value = datetime.datetime(2023, 1, 20, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=115389,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=115389,
    #         nav_per_unit=1,
    #         total_nav=115389,
    #         aum=115389 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=4.022,
    #         redeemed_units=112382,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 10, 12, 0, 0).date(),
    #         units=3007,
    #         nav_per_unit=4.022,
    #         total_nav=3007 * 4.022,
    #         aum=3007 * 4.022,
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
    #         units=3007,
    #         nav_per_unit=6.12,
    #         total_nav=3007 * 6.12,
    #         aum=3007 * 6.12,
    #     )
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == pytest.approx(5.12, abs=1e-2)
    #
    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_twrr5(self, mocked_timezone, single_portfolio):
    #     mocked_timezone.return_value = datetime.datetime(2023, 1, 29, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=233518,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=233518,
    #         nav_per_unit=1,
    #         total_nav=233518,
    #         aum=233518 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.5959,
    #         redeemed_units=16781,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 10, 12, 0, 0).date(),
    #         units=216737,
    #         nav_per_unit=0.5959,
    #         total_nav=216737 * 0.5959,
    #         aum=216737 * 0.5959,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2923,
    #         redeemed_units=72638,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
    #         units=144099,
    #         nav_per_unit=0.2923,
    #         total_nav=144099 * 0.2923,
    #         aum=144099 * 0.2923,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2628,
    #         redeemed_units=135643,
    #         datetime=datetime.datetime(2023, 1, 29, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 29, 12, 0, 0).date(),
    #         units=8456,
    #         nav_per_unit=0.2628,
    #         total_nav=8456 * 0.2628,
    #         aum=8456 * 0.2628,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == pytest.approx(-0.73, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_mwrr1(self, mocked_timezone, single_portfolio):
    #     mocked_timezone.return_value = datetime.datetime(2023, 1, 31, 12, 0, 0)
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=156135,
    #         nav_per_unit=1,
    #         total_nav=156135,
    #         aum=156135 * 1,
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=234432,
    #         datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 8, 12, 0, 0).date(),
    #         units=234432,
    #         nav_per_unit=1,
    #         total_nav=234432,
    #         aum=234432 * 1,
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=166415,
    #         datetime=datetime.datetime(2023, 1, 13, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 13, 12, 0, 0).date(),
    #         units=166415,
    #         nav_per_unit=1,
    #         total_nav=166415,
    #         aum=166415 * 1,
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=15152,
    #         datetime=datetime.datetime(2023, 1, 24, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 24, 12, 0, 0).date(),
    #         units=15152,
    #         nav_per_unit=1,
    #         total_nav=15152,
    #         aum=15152 * 1,
    #     )
    #
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 31, 12, 0, 0).date(),
    #         units=57600,
    #         nav_per_unit=1,
    #         total_nav=57600,
    #         aum=57600 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.monthly_mwrr == p.mwrr == pytest.approx(-1.17, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_mwrr2(self, mocked_timezone, single_portfolio):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     end_date = start_date + datetime.timedelta(days=60)
    #     mocked_timezone.return_value = end_date
    #     start_date = start_date.date()
    #     end_date = end_date.date()
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=start_date,
    #         units=313550,
    #         nav_per_unit=1,
    #         total_nav=313550,
    #         aum=313550 * 1,
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=23424,
    #         datetime=start_date + datetime.timedelta(days=16),
    #     )
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=66334,
    #         datetime=start_date + datetime.timedelta(days=43),
    #     )
    #
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=23422,
    #         datetime=start_date + datetime.timedelta(days=59),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=end_date,
    #         units=45393,
    #         nav_per_unit=1,
    #         total_nav=45393,
    #         aum=45393 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.mwrr == pytest.approx(-0.96, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_mwrr3(self, mocked_timezone, single_portfolio):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     end_date = start_date + datetime.timedelta(days=90)
    #     mocked_timezone.return_value = end_date
    #     start_date = start_date.date()
    #     end_date = end_date.date()
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=start_date,
    #         units=3516,
    #         nav_per_unit=1,
    #         total_nav=3516,
    #         aum=3516 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=4572,
    #         datetime=start_date + datetime.timedelta(days=45),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=4222,
    #         datetime=start_date + datetime.timedelta(days=72),
    #     )
    #
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=1,
    #         datetime=start_date + datetime.timedelta(days=83),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=end_date,
    #         units=21325,
    #         nav_per_unit=1,
    #         total_nav=21325,
    #         aum=21325 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.mwrr == pytest.approx(69, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_mwrr4(self, mocked_timezone, single_portfolio):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     end_date = start_date + datetime.timedelta(days=180)
    #     mocked_timezone.return_value = end_date
    #     start_date = start_date.date()
    #     end_date = end_date.date()
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=start_date,
    #         units=115389,
    #         nav_per_unit=1,
    #         total_nav=115389,
    #         aum=115389 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=452000,
    #         datetime=start_date + datetime.timedelta(days=1),
    #     )
    #
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=end_date,
    #         units=642137,
    #         nav_per_unit=1,
    #         total_nav=642137,
    #         aum=642137 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.mwrr == pytest.approx(-2.92, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_mwrr5(self, mocked_timezone, single_portfolio):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     end_date = start_date + datetime.timedelta(days=365)
    #     mocked_timezone.return_value = end_date
    #     start_date = start_date.date()
    #     end_date = end_date.date()
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=start_date,
    #         units=233518,
    #         nav_per_unit=1,
    #         total_nav=233518,
    #         aum=233518 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=10000,
    #         datetime=start_date + datetime.timedelta(days=5),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=21232,
    #         datetime=start_date + datetime.timedelta(days=185),
    #     )
    #
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=35647,
    #         datetime=start_date + datetime.timedelta(days=315),
    #     )
    #
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=end_date,
    #         units=321568,
    #         nav_per_unit=1,
    #         total_nav=321568,
    #         aum=321568 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #
    #     assert p.annual_mwrr == p.mwrr == pytest.approx(0.74, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_portfolioWithOneYearOfDataExists_portfolioAnalyzerCreated_annualAndMonthlyMWRRCalculatedCorrectly(
    #     self, mocked_timezone, single_portfolio
    # ):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     end_date = start_date + datetime.timedelta(days=365)
    #     mocked_timezone.return_value = end_date
    #     start_date = start_date.date()
    #     end_date = end_date.date()
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=start_date,
    #         units=233518,
    #         nav_per_unit=1,
    #         total_nav=233518,
    #         aum=233518 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=10000,
    #         datetime=start_date + datetime.timedelta(days=5),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=21232,
    #         datetime=start_date + datetime.timedelta(days=185),
    #     )
    #
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=1,
    #         redeemed_units=35647,
    #         datetime=start_date + datetime.timedelta(days=315),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.date(2023, 12, 2),
    #         units=321568,
    #         nav_per_unit=2,
    #         total_nav=321568 * 2,
    #         aum=321568 * 1,
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=end_date,
    #         units=321568,
    #         nav_per_unit=1,
    #         total_nav=321568,
    #         aum=321568 * 1,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.annual_mwrr == p.mwrr == pytest.approx(0.74, abs=1e-02)
    #     assert p.monthly_mwrr == pytest.approx(-0.5, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_portfolioWithMoreThanOneYearOfDataExists_analyzerCreated_AnnualTWRRCaluculatedCorrectly(
    #     self, mocked_timezone, single_portfolio
    # ):
    #     mocked_timezone.return_value = datetime.datetime(2024, 1, 1, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=233518,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=233518,
    #         nav_per_unit=1,
    #         total_nav=233518,
    #         aum=233518 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.5959,
    #         redeemed_units=16781,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 10, 12, 0, 0).date(),
    #         units=216737,
    #         nav_per_unit=0.5959,
    #         total_nav=216737 * 0.5959,
    #         aum=216737 * 0.5959,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2923,
    #         redeemed_units=72638,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 20, 12, 0, 0).date(),
    #         units=144099,
    #         nav_per_unit=0.2923,
    #         total_nav=144099 * 0.2923,
    #         aum=144099 * 0.2923,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2628,
    #         redeemed_units=135643,
    #         datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2024, 1, 1, 12, 0, 0).date(),
    #         units=8456,
    #         nav_per_unit=0.2628,
    #         total_nav=8456 * 0.2628,
    #         aum=8456 * 0.2628,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.twrr == p.annual_twrr == pytest.approx(-0.73, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_portfolioWithMoreThanOneYearOfDataExists_analyzerCreated_monthlyTWRRCaluculatedCorrectly(
    #     self, mocked_timezone, single_portfolio
    # ):
    #     mocked_timezone.return_value = datetime.datetime(2023, 3, 31, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=233518,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=233518,
    #         nav_per_unit=1,
    #         total_nav=233518,
    #         aum=233518 * 1,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.5959,
    #         redeemed_units=16781,
    #         datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 2, 1, 12, 0, 0).date(),
    #         units=216737,
    #         nav_per_unit=0.5959,
    #         total_nav=216737 * 0.5959,
    #         aum=216737 * 0.5959,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2923,
    #         redeemed_units=72638,
    #         datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 3, 1, 12, 0, 0).date(),
    #         units=144099,
    #         nav_per_unit=0.2923,
    #         total_nav=144099 * 0.2923,
    #         aum=144099 * 0.2923,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2628,
    #         redeemed_units=135643,
    #         datetime=datetime.datetime(2023, 3, 31, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 3, 31, 12, 0, 0).date(),
    #         units=8456,
    #         nav_per_unit=0.2628,
    #         total_nav=8456 * 0.2628,
    #         aum=8456 * 0.2628,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.monthly_twrr == pytest.approx(-0.10, abs=1e-02)
    #
    # @mock.patch('django.utils.timezone.now')
    # @pytest.mark.django_db()
    # def test_portfolioWithDataExists_portfolioAnalyzed_dailyTWRRDataCalculatedCorrectly(
    #     self, mocked_timezone, single_portfolio
    # ):
    #     mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=100,
    #         issued_units=10,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 1, 12, 0, 0).date(),
    #         units=10,
    #         nav_per_unit=100,
    #         total_nav=100 * 10,
    #         aum=100 * 10,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=110,
    #         redeemed_units=1,
    #         datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 2, 12, 0, 0).date(),
    #         units=9,
    #         nav_per_unit=110,
    #         total_nav=9 * 110,
    #         aum=9 * 110,
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=120,
    #         redeemed_units=2,
    #         datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
    #     )
    #     PortfolioStatistics.objects.create(
    #         portfolio=single_portfolio,
    #         date=datetime.datetime(2023, 1, 3, 12, 0, 0).date(),
    #         units=7,
    #         nav_per_unit=120,
    #         total_nav=120 * 7,
    #         aum=120 * 7,
    #     )
    #     p = PortfolioPerformanceAnalyzer(single_portfolio)
    #     assert p.daily_twrr == pytest.approx(0.090, abs=1e-02)
    #
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_portfolioWithDataExists_portfolioAnalyzedForADate_twrrCalculatedCorrectly(
    #     self, single_portfolio, dummy_action
    # ):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     target_date = start_date + datetime.timedelta(days=365)
    #     target_date = target_date.date()
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=233518,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.5959,
    #         redeemed_units=16781,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         action=dummy_action,
    #         total_value_change=-94364,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2923,
    #         redeemed_units=72638,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         total_value_change=-65801,
    #         portfolio=single_portfolio,
    #         action=dummy_action,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2628,
    #         redeemed_units=135643,
    #         datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         total_value_change=-2222,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
    #         action=dummy_action,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
    #     assert p.twrr == p.annual_twrr == pytest.approx(-0.73, abs=1e-02)
    #
    # @mock.patch(
    #     'portfolios.portfolio_analyzer.PortfolioPerformanceAnalyzer._get_portfolio_start_date',
    #     mocked_start_date,
    # )
    # @pytest.mark.django_db()
    # def test_portfolioWithDataExists_portfolioAnalyzedForADate_gainCalculatedCorrectly(
    #     self, single_portfolio, dummy_action
    # ):
    #     start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    #     target_date = start_date + datetime.timedelta(days=365)
    #     target_date = target_date.date()
    #     Deposit.objects.create(
    #         portfolio=single_portfolio,
    #         issuance_nav_per_unit=1,
    #         issued_units=233518,
    #         datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.5959,
    #         redeemed_units=16781,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         action=dummy_action,
    #         total_value_change=-94364,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2923,
    #         redeemed_units=72638,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         total_value_change=-65801,
    #         portfolio=single_portfolio,
    #         action=dummy_action,
    #         datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
    #     )
    #     Withdrawal.objects.create(
    #         portfolio=single_portfolio,
    #         redemption_nav_per_unit=0.2628,
    #         redeemed_units=135643,
    #         datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
    #     )
    #     ReceivableChange.objects.create(
    #         total_value_change=-2222,
    #         portfolio=single_portfolio,
    #         datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
    #         action=dummy_action,
    #     )
    #
    #     p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
    #     assert p.gain == -162387.0
    #     assert p.daily_gain == -2222
    #     assert p.monthly_gain == -2222
    #     assert p.annual_gain == -162387.0

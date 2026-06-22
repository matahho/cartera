import datetime
import zoneinfo
from unittest import mock

import pytest
import pytz
from django.utils import timezone
from model_bakery import baker

from actions.buys.models import Buy
from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.models import ActorChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from core.singleton import SingletonMetaClass
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from receivables.models import Receivable
from securities.models import Security, SecurityChange


def mocked_start_datetime(self):
    return datetime.datetime(2023, 1, 1, 0, 0, 1, tzinfo=pytz.utc)


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date', lambda self, x, y: 100
)
class TestPortfolioAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioWithNoAction_portfolioAnalyzed_noExceptionRaised(
        self, single_portfolio
    ):
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.aum == 0
        assert analyzer.nav_components.total_nav == 0
        assert analyzer.nav_components.balance == 0
        assert analyzer.nav_components.units == 0
        assert analyzer.nav_components.value_of_receivables == 0
        assert analyzer.nav_components.value_of_derivatives == 0
        assert analyzer.nav_components.value_of_stocks == 0
        assert analyzer.twrr is None
        assert analyzer.mwrr is None

    @pytest.mark.django_db()
    def test_portfolioOwningOption_portfolioAnalyzed_valueOfOptionsCalculatedCorrectly(
        self, single_portfolio, put_security_900, call_security_1100
    ):
        Buy.objects.create_manual(
            security=put_security_900,
            volume=100,
            inoperative_price=1000,
            total_value=100 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        Sale.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_stocks == 0
        assert analyzer.nav_components.value_of_derivatives == -100 * 1000
        assert analyzer.nav_components.aum == 0
        assert analyzer.nav_components.total_nav == 0

    @pytest.mark.django_db()
    def test_portfolioOwingOption_portfolioAnalyzed_aumCalculatedCorrectly(
        self, single_portfolio, put_security_900, call_security_1100
    ):
        Sale.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_derivatives == -200 * 1000
        assert analyzer.nav_components.value_of_stocks == 0
        assert analyzer.nav_components.aum == 0
        assert analyzer.nav_components.total_nav == 0

    @pytest.mark.django_db()
    def test_portfolioOwingOptionAndSecurityExists_portfolioAnalyzed_valueOfNavMinusCommissionCalculatedCorrectly(
        self,
        single_portfolio,
        put_security_900,
        call_security_1100,
        determined_security,
    ):
        Deposit.objects.create_manual(
            issuance_nav_per_unit=10_000,
            issued_units=10_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=100,
            volume=1_000,
            total_value=100_000,
        )
        Sale.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_stocks == 100 * 1_000
        assert analyzer.nav_components.value_of_derivatives == -200 * 1_000
        assert analyzer.nav_components.value_of_stocks == 1_000 * 100

        assert (
            analyzer.nav_components.aum
            == analyzer.nav_components.total_nav
            == 10_000 * 10_000
        )
        assert analyzer._calculation_context.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            timezone.now()
        ) == 10_000 * 10_000 - (
            1_000 * 100 * Security.STOCK_SALE_DEFAULT_COMMISSION_RATE
        )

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
        analyzer.calculate_all()
        assert analyzer.nav_components.balance == 4_000_000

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
        analyzer.calculate_all()
        assert analyzer.nav_components.balance == -10_000_000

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
        analyzer.calculate_all()
        assert analyzer.nav_components.units == 4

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
        analyzer.calculate_all()
        assert analyzer.nav_components.units == -5

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithReceivableWithPaydaysExists_checkIfReceivablesAreAdjustedCorrectly_allOK(
        self,
        mocked_timezone,
        single_portfolio,
        dummy_action,
        securities,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 2, 10, 50, 0, tzinfo=pytz.utc
        )

        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 1, 1, 5, 0, 0),
            portfolio=single_portfolio,
            security=securities[0],
            action=dummy_action,
            volume_change=1,
        )
        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 1, 1, 5, 0, 0),
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
            volume_change=1,
        )

        DPS.objects.create_manual(
            dividend_per_share=5_000_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            payday=datetime.date(2024, 1, 2),
            security=securities[0],
            share_count=1,
        )

        DPS.objects.create_manual(
            dividend_per_share=1_000_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 50, 0),
            payday=datetime.date(2024, 1, 2),
            security=securities[1],
            share_count=1,
        )

        analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=datetime.date(2023, 1, 2)
        )
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_receivables == 4_800_000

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
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=200,
            is_tradable=False,
            portfolio=single_portfolio,
            security=securities[0],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=300,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=200,
            is_tradable=False,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_stocks == 80_000
        assert analyzer.nav_components.value_of_derivatives == 0

    @pytest.mark.django_db()
    def test_portfolioWithAllChanges_checkNAVandAUMisCalculatedCorrectly_allOK(
        self, single_portfolio, securities, dummy_action
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=100_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 3, 12, 0, 0),
        )
        baker.make(
            'units.UnitsChange',
            volume_change=1000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 4, 12, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.units == 1000
        assert analyzer.nav_components.total_nav == 100_000
        assert analyzer.nav_components.aum == 100_000

        baker.make(
            'balance.BalanceChange',
            change_amount=-100_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 5, 12, 0, 0),
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=1_000,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 6, 12, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.units == 1000
        assert analyzer.nav_components.total_nav == 100_000
        assert analyzer.nav_components.aum == 100_000

        baker.make(
            'balance.BalanceChange',
            change_amount=50_000,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 7, 12, 0, 0),
        )
        baker.make(
            'securities.SecurityChange',
            volume_change=-500,
            portfolio=single_portfolio,
            security=securities[1],
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 8, 12, 0, 0),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.units == 1000
        assert analyzer.nav_components.total_nav == 100_000
        assert analyzer.nav_components.aum == 100_000

    @pytest.mark.django_db()
    def test_portfolioWithWithdrawalAndDepositActions_checkUnitsAndNAVCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        deposit = baker.prepare(
            Deposit,
            datetime=(timezone.now() - datetime.timedelta(days=1)).astimezone(
                tz=zoneinfo.ZoneInfo('Asia/Tehran')
            ),
            issuance_nav_per_unit=150_000,
            issued_units=300,
            portfolio=single_portfolio,
        )
        deposit.set_actor(ActorChoice.MANUAL)
        deposit.save()
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.units == deposit.issued_units
        assert (
            analyzer.nav_components.total_nav
            == deposit.issued_units * deposit.issuance_nav_per_unit
        )
        assert analyzer.nav_components.aum == 45_000_000

        withdrawal = baker.prepare(
            Withdrawal,
            datetime=(timezone.now() - datetime.timedelta(days=1)).astimezone(
                tz=zoneinfo.ZoneInfo('Asia/Tehran')
            ),
            redemption_nav_per_unit=100_000,
            redeemed_units=200,
            portfolio=single_portfolio,
        )
        withdrawal.set_actor(ActorChoice.MANUAL)
        withdrawal.save()
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert (
            analyzer.nav_components.units
            == deposit.issued_units - withdrawal.redeemed_units
        )
        assert (
            analyzer.nav_components.total_nav
            == deposit.issued_units * deposit.issuance_nav_per_unit
            - withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit
        )

        assert analyzer.nav_components.aum == 25_000_000

    @pytest.mark.django_db()
    def test_portfolioWithOverallMinusBalanceChanges_getAUMAndNAV_AUMIsGreaterThanNAV(
        self, single_portfolio, dummy_action, determined_security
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
            security=determined_security,
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.aum == 10_000_000
        assert analyzer.nav_components.total_nav == 0

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr1(
        self, mocked_timezone, single_portfolio, dummy_action, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 3, 12, 0, 0, tzinfo=pytz.utc
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            deposit_price=100,
            deposit_volume=10,
            total_paid_amount=1,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            security=determined_security,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=120,
            redeemed_units=2,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=90,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            action=dummy_action,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == pytest.approx(0.2, abs=1e-02)
        assert p.annual_twrr is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr2(self, mocked_timezone, single_portfolio, dummy_action):
        mocked_timezone.return_value = datetime.datetime(
            2023, 2, 5, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=15613.5,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=16641.5,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            change_amount=47987,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
            action=dummy_action,
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=15152,
            issued_units=1,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            portfolio=single_portfolio,
            change_amount=93468.0,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=23443.2,
            issued_units=10,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-61442.0,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == pytest.approx(0.42, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr3(self, mocked_timezone, single_portfolio, dummy_action):
        mocked_timezone.return_value = datetime.datetime(
            2023, 2, 5, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=3516,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1.6589,
            redeemed_units=2756,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
            change_amount=2316.6924,
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=5.7157,
            redeemed_units=739,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=3083.1679999999997,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=8.09,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=50.86030009999996,
            datetime=datetime.datetime(2023, 2, 5, 12, 0, 0),
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == pytest.approx(7.13, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr4(self, mocked_timezone, single_portfolio, dummy_action):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 20, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=115389,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=4.022,
            redeemed_units=112382,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=348705.558,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=6308.68600000002,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == pytest.approx(5.12, abs=1e-2)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_twrr5(self, mocked_timezone, single_portfolio, dummy_action):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 29, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-94364.6238,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-65801.35319999998,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2023, 1, 29, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-4250.9205000000065,
            datetime=datetime.datetime(2023, 1, 29, 12, 0, 0),
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == pytest.approx(-0.73, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrr1(
        self, mocked_timezone, single_portfolio, dummy_action, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 31, 12, 0, 0, tzinfo=pytz.utc
        )

        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            deposit_volume=1561,
            deposit_price=1_00,
            total_paid_amount=1,
            security=determined_security,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=234432,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-156135,
            datetime=datetime.datetime(2023, 1, 8, 12, 0, 0),
        )

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=166415,
            datetime=datetime.datetime(2023, 1, 13, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-234432,
            datetime=datetime.datetime(2023, 1, 13, 12, 0, 0),
        )

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=15152,
            datetime=datetime.datetime(2023, 1, 24, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=-166415,
            datetime=datetime.datetime(2023, 1, 24, 12, 0, 0),
        )

        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            change_amount=27296,
            datetime=datetime.datetime(2023, 1, 31, 12, 0, 0),
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.monthly_mwrr == p.mwrr == pytest.approx(-1.2, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrr2(
        self, mocked_timezone, single_portfolio, dummy_action, determined_security
    ):
        start_datetime = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_datetime + datetime.timedelta(days=60)
        mocked_timezone.return_value = end_date
        end_date = end_date.date()
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=313550,
            datetime=start_datetime,
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            deposit_volume=234.24,
            deposit_price=100,
            total_paid_amount=234.24 * 100,
            security=determined_security,
            datetime=start_datetime + datetime.timedelta(days=16),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=66334,
            datetime=start_datetime + datetime.timedelta(days=43),
        )

        SecurityWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            withdrawal_volume=234.22,
            withdrawal_price=100,
            security=determined_security,
            datetime=start_datetime + datetime.timedelta(days=59),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=end_date,
            change_amount=-334493,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.mwrr == pytest.approx(-0.96, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrr3(self, mocked_timezone, single_portfolio, dummy_action):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_date + datetime.timedelta(days=90)
        mocked_timezone.return_value = end_date
        start_date = start_date.date()
        end_date = end_date.date()
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=3516,
            datetime=start_date,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=4572,
            datetime=start_date + datetime.timedelta(days=45),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=4222,
            datetime=start_date + datetime.timedelta(days=72),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=1,
            datetime=start_date + datetime.timedelta(days=83),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=end_date,
            change_amount=26604,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.mwrr == pytest.approx(69, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrr4(self, mocked_timezone, single_portfolio, dummy_action):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_date + datetime.timedelta(days=180)
        mocked_timezone.return_value = end_date
        start_date = start_date.date()
        end_date = end_date.date()
        Deposit.objects.create_manual(
            issued_units=115389,
            issuance_nav_per_unit=1,
            datetime=start_date,
            portfolio=single_portfolio,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=452000,
            datetime=start_date + datetime.timedelta(days=1),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=end_date,
            change_amount=978748,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.mwrr == pytest.approx(-2.92, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrr5(self, mocked_timezone, single_portfolio, dummy_action):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_date + datetime.timedelta(days=365)
        mocked_timezone.return_value = end_date
        start_date = start_date.date()
        end_date = end_date.date()
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issued_units=233518,
            issuance_nav_per_unit=1,
            datetime=start_date,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=10000,
            datetime=start_date + datetime.timedelta(days=5),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=21232,
            datetime=start_date + datetime.timedelta(days=185),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=35647,
            datetime=start_date + datetime.timedelta(days=315),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            datetime=end_date,
            action=dummy_action,
            change_amount=154929,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()

        assert p.annual_mwrr == p.mwrr == pytest.approx(0.74, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioWithOneYearOfDataExists_portfolioAnalyzerCreated_annualAndMonthlyMWRRCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_date + datetime.timedelta(days=365)
        mocked_timezone.return_value = end_date
        start_date = start_date.date()
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=start_date,
            issued_units=233518,
            issuance_nav_per_unit=1,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=10000,
            datetime=start_date + datetime.timedelta(days=5),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=21232,
            datetime=start_date + datetime.timedelta(days=185),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=35647,
            datetime=start_date + datetime.timedelta(days=315),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            datetime=datetime.date(2023, 12, 3),
            action=dummy_action,
            change_amount=154929,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.annual_mwrr == p.mwrr == pytest.approx(0.74, abs=1e-02)
        assert p.monthly_mwrr == pytest.approx(0.92, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioWithMoreThanOneYearOfDataExists_analyzerCreated_AnnualTWRRCaluculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(
            2024, 1, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
            change_amount=-94364.6238,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
            change_amount=-65801.35319999998,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            change_amount=-4250.9205000000065,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == p.annual_twrr == pytest.approx(-0.73, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioWithMoreThanOneYearOfDataExists_analyzerCreated_monthlyTWRRCaluculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 3, 31, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
            change_amount=-94364.6238,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
            change_amount=-65801.35319999998,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2023, 3, 31, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 3, 31, 12, 0, 0),
            change_amount=-4250.9205000000065,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.monthly_twrr == pytest.approx(-0.10, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioWithDataExists_portfolioAnalyzed_dailyTWRRDataCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 3, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=120,
            redeemed_units=2,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=90,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.daily_twrr == pytest.approx(0.090, abs=1e-02)
        assert p.daily_mwrr == pytest.approx(0.090, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioWithDataExists_portfolioAnalyzedForADate_twrrCalculatedCorrectly(
        self, single_portfolio, dummy_action
    ):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
        target_date = start_date + datetime.timedelta(days=365)
        target_date = target_date.date()
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
        p.calculate_all()
        assert p.twrr == p.annual_twrr == pytest.approx(-0.72, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioWithDataExists_portfolioAnalyzedForADate_gainCalculatedCorrectly(
        self,
        single_portfolio,
        dummy_action,
        determined_security,
        dummy_dps_action,
        stock_right_security_with_original_security,
    ):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
        target_date = start_date + datetime.timedelta(days=365)
        target_date = target_date.date()

        SecurityChange.objects.create(
            datetime=datetime.datetime(2024, 1, 1, 10, 0, 0),
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )

        dismissal = StockRightDismissal.objects.create_manual(
            total_receivable_amount=135643 * 0.2628,
            dismissed_volume=1,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )
        receivable_ = Receivable.objects.get(causal_action=dismissal)

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            receivable=receivable_,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-135643 * 0.2628,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
        p.calculate_all()
        assert int(p.gain) == -162387
        assert int(p.daily_gain) == -2222.0
        assert int(p.monthly_gain) == -2222.0
        assert int(p.annual_gain) == -162387

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_mwrrWithCheckoutAndWithdrawal(
        self,
        mocked_timezone,
        single_portfolio,
        dummy_action,
        determined_security,
        dummy_dps_action,
        stock_right_security_with_original_security,
    ):
        start_datetime = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_datetime + datetime.timedelta(days=60)
        mocked_timezone.return_value = end_date
        end_date = end_date.date()

        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 10, 10, 10, 0, 0),
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )

        dismissal = StockRightDismissal.objects.create_manual(
            total_receivable_amount=23422,
            dismissed_volume=1,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )
        receivable_ = Receivable.objects.get(causal_action=dismissal)

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=313550,
            datetime=start_datetime,
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            deposit_volume=234.24,
            deposit_price=100,
            total_paid_amount=234.24 * 100,
            security=determined_security,
            datetime=start_datetime + datetime.timedelta(days=16),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=66334,
            datetime=start_datetime + datetime.timedelta(days=43),
        )

        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            receivable=receivable_,
            datetime=start_datetime + datetime.timedelta(days=59),
        )
        BalanceChange.objects.create(
            change_amount=-23422,
            datetime=start_datetime + datetime.timedelta(days=59),
            portfolio=single_portfolio,
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=end_date,
            change_amount=-334493,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.mwrr == pytest.approx(-0.96, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioWithDataExists_portfolioAnalyzedForADateThatIsBeforePortflioStartDate_gainIsNone(
        self, single_portfolio, dummy_action, determined_security, receivable
    ):
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            receivable=receivable,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        target_date = datetime.date(1914, 1, 1)
        p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
        p.calculate_all()
        assert p.gain is None
        assert p.daily_gain is None
        assert p.monthly_gain is None
        assert p.annual_gain is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioWithDataExist_denominatorOfTWRRIsZero_TWRRIsNone(
        self, mocked_timezone, single_portfolio, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 4, 12, 0, 0, tzinfo=pytz.utc
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issued_units=110,
            issuance_nav_per_unit=1,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            security=determined_security,
            dividend_per_share=11,
            share_count=0,
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            security=determined_security,
            dividend_per_share=11,
            share_count=0,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr is None
        assert p.annual_twrr is None

    @pytest.mark.django_db()
    def test_portfolioOwnsMultipleKindOfSecurities_portfolioAnazlyzed_saleCommissionOfEachKindCalculatedCorrectly(
        self,
        single_portfolio,
        determined_security,
        tweaked_fara_bourse_sales_rate_commissions,
        fara_bourse_security,
        monkeypatch,
    ):
        monkeypatch.setattr(SingletonMetaClass, '_instances', {})
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issued_units=2000,
            issuance_nav_per_unit=1,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=10,
            total_value=1000,
            inoperative_price=100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            security=determined_security,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=10,
            total_value=1000,
            inoperative_price=100,
            datetime=datetime.datetime(2023, 1, 1, 13, 0, 0),
            security=fara_bourse_security,
        )

        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.calculate_all()
        assert analyzer.nav_components.value_of_stocks == 2_000
        assert analyzer.nav_components.value_of_stocks_minus_commission == 1000 * (
            1 - 0.5038
        ) + 1000 * (1 - 0.0088)
        assert analyzer.nav_components.total_nav_minus_commission == 1000 * (
            1 - 0.5038
        ) + 1000 * (1 - 0.0088)

    @pytest.mark.django_db()
    def test_portfolioAndFiscalDateExists_portfolioAnalyzed_fiscalYearGainCalculatedCorrectly(
        self,
        single_portfolio,
        dummy_action,
        determined_security,
        dummy_dps_action,
        stock_right_security_with_original_security,
    ):
        start_date = datetime.date(
            2023,
            1,
            1,
        )
        target_date = start_date + datetime.timedelta(days=365)

        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=start_date,
            end_date=datetime.date(2040, 1, 1),
        )

        # This SecurityChange happened before the targeted fiscal year
        SecurityChange.objects.create(
            datetime=datetime.datetime(2020, 1, 1, 10, 0, 0),
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=1,
        )

        SecurityChange.objects.create(
            datetime=datetime.datetime(2024, 1, 1, 10, 0, 0),
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )

        dismissal = StockRightDismissal.objects.create_manual(
            total_receivable_amount=135643 * 0.2628,
            dismissed_volume=1,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )
        receivable_ = Receivable.objects.get(causal_action=dismissal)

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            receivable=receivable_,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-135643 * 0.2628,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio, target_date)
        p.calculate_all()
        assert int(p.fiscal_year_gain) == -162387
        assert int(p.daily_gain) == -2222.0
        assert int(p.monthly_gain) == -2222.0
        assert int(p.annual_gain) == -162387

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioAndFiscalDateExists_portfolioAnalyzed_fiscalYearTWRRCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 3, 31, 12, 0, 0, tzinfo=pytz.utc
        )

        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=timezone.now() - datetime.timedelta(days=30),
            end_date=timezone.now(),
        )

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
            change_amount=-94364.6238,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
            change_amount=-65801.35319999998,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2023, 3, 31, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 3, 31, 12, 0, 0),
            change_amount=-4250.9205000000065,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.fiscal_year_twrr == pytest.approx(-0.10, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioAndFiscalDateExists_portfolioAnalyzed_fiscalYearMWRRCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action, determined_security
    ):
        start_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_date = start_date + datetime.timedelta(days=365)
        mocked_timezone.return_value = end_date
        start_date = start_date.date()

        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=timezone.now() - datetime.timedelta(days=30),
            end_date=timezone.now(),
        )

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=start_date,
            issued_units=233518,
            issuance_nav_per_unit=1,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=10000,
            datetime=start_date + datetime.timedelta(days=5),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=21232,
            datetime=start_date + datetime.timedelta(days=185),
        )

        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=35647,
            datetime=start_date + datetime.timedelta(days=315),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            datetime=datetime.date(2023, 12, 3),
            action=dummy_action,
            change_amount=154929,
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.fiscal_year_mwrr == p.monthly_mwrr == pytest.approx(0.92, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioWithoutFiscalYearExists_portfolioAnalyzed_fiscalYearCalculationsReturnNull(
        self, single_portfolio, dummy_action, determined_security
    ):
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        )

        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.monthly_gain == 0.0
        assert p.fiscal_year_twrr is None
        assert p.fiscal_year_mwrr is None
        assert p.fiscal_year_gain is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_FiscalYearStartDateIsLessThanPortfolioStartDate_analyzerCalled_fiscalYearCalculatedFromPortfolioStartDate(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(
            2024, 1, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=timezone.now() - datetime.timedelta(days=365 * 100),
            end_date=timezone.now(),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
            change_amount=-94364.6238,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
            change_amount=-65801.35319999998,
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            change_amount=-4250.9205000000065,
        )
        p = PortfolioPerformanceAnalyzer(single_portfolio)
        p.calculate_all()
        assert p.twrr == p.annual_twrr == pytest.approx(-0.73, abs=1e-02)
        assert p.fiscal_year_twrr == p.twrr

import datetime

import pytest

from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from receivables.models import Receivable
from securities.models import SecurityChange


class TestPortfolioManagerAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioManagerWithNoAction_portfolioManagerAnalyzed_noExceptionRaised(
        self,
        user,
        single_portfolio,
    ):
        PortfolioManagerPerformanceAnalyzer(user).calculate_all()

    @pytest.mark.django_db()
    def test_portfolioManagerWithOneDummyAction_portfolioManagerAnalyzed_noExceptionRaised(
        self, user, single_portfolio, dummy_action
    ):
        analyzer = PortfolioManagerPerformanceAnalyzer(user)
        analyzer.calculate_all()

        assert analyzer.twrr is None
        assert analyzer.daily_twrr is None
        assert analyzer.monthly_twrr is None
        assert analyzer.annual_twrr is None

    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfoliosExists_portfolioManagerAnalyzed_correctDataCalculated(
        self,
        user,
        portfolios,
        dummy_action,
        determined_security,
        stock_right_security_with_original_security,
    ):
        target_date = datetime.date(2023, 1, 3)
        Deposit.objects.create_manual(
            portfolio=portfolios[0],
            issuance_nav_per_unit=100,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[0],
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 1, 2, 11, 0, 0),
            portfolio=portfolios[0],
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )
        StockRightDismissal.objects.create_manual(
            total_receivable_amount=100,
            dismissed_volume=1,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[0],
            redemption_nav_per_unit=120,
            redeemed_units=2,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 1, 3, 11, 0, 0),
            portfolio=portfolios[0],
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )
        StockRightDismissal.objects.create_manual(
            total_receivable_amount=90,
            dismissed_volume=1,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )

        p = PortfolioManagerPerformanceAnalyzer(user, target_date)
        p.calculate_all()
        assert p.twrr == pytest.approx(0.19, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioManagerWithMoreThanOneYearOfDataExists_analyzerCreated_AnnualTWRRCaluculatedCorrectly(
        self, portfolios, dummy_action, user
    ):
        target_date = datetime.datetime(2024, 1, 1, 12, 0, 0)
        Deposit.objects.create_manual(
            portfolio=portfolios[0],
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[0],
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=portfolios[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioManagerPerformanceAnalyzer(user, target_date.date())
        p.calculate_all()
        assert p.twrr == p.annual_twrr == pytest.approx(-0.72, abs=1e-02)

    @pytest.mark.django_db()
    def test_portfolioManagerWithMoreThanOneYearOfDataExists_analyzerCreated_gainsCaluculatedCorrectly(
        self,
        portfolios,
        dummy_action,
        user,
        determined_security,
        dummy_dps_action,
        stock_right_security_with_original_security,
    ):
        target_date = datetime.datetime(2024, 1, 1, 12, 0, 0)

        SecurityChange.objects.create(
            datetime=datetime.datetime(2023, 1, 20, 11, 0, 0),
            portfolio=portfolios[0],
            security=stock_right_security_with_original_security,
            action=dummy_action,
            volume_change=1,
        )
        dismissal = StockRightDismissal.objects.create_manual(
            total_receivable_amount=72638 * 0.2923,
            dismissed_volume=1,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
            stock_right_security=stock_right_security_with_original_security,
        )
        receivable_ = Receivable.objects.get(causal_action=dismissal)

        Deposit.objects.create_manual(
            portfolio=portfolios[0],
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[0],
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=1,
            receivable=receivable_,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-72638 * 0.2923,
            portfolio=portfolios[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=portfolios[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioManagerPerformanceAnalyzer(user, target_date.date())
        p.calculate_all()
        assert p.gain == pytest.approx(-162387, abs=1)
        assert p.daily_gain == pytest.approx(-2222.0, abs=1e-5)
        assert p.monthly_gain == pytest.approx(-2222.0, abs=1e-5)
        assert p.annual_gain == pytest.approx(-162387, abs=1)

    @pytest.mark.django_db()
    def test_portfolioManagerWithDataExists_portfolioManagerAnalyzedForADateThatIsBeforeFirstActionDate_gainIsNone(
        self, portfolios, dummy_action, user, determined_security, receivable
    ):
        target_date = datetime.datetime(1914, 1, 1, 12, 0, 0)
        Deposit.objects.create_manual(
            portfolio=portfolios[0],
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[0],
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        BalanceChange.objects.create(
            action=dummy_action,
            change_amount=-94364,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=1,
            receivable=receivable,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-65801,
            portfolio=portfolios[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create_manual(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        BalanceChange.objects.create(
            change_amount=-2222,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioManagerPerformanceAnalyzer(user, target_date.date())
        p.calculate_all()
        assert p.gain is None
        assert p.daily_gain is None
        assert p.monthly_gain is None
        assert p.annual_gain is None

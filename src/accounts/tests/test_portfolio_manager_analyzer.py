import datetime
from unittest import mock

import pytest

from accounts.analyzer import PortfolioManagerAnalyzer
from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from receivables.models import ReceivableChange


class TestPortfolioManagerAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioManagerWithNoAction_portfolioManagerAnalyzed_noExceptionRaised(
        self,
        user,
        single_portfolio,
    ):
        PortfolioManagerAnalyzer(user)

    @pytest.mark.django_db()
    def test_portfolioManagerWithOneDummyAction_portfolioManagerAnalyzed_noExceptionRaised(
        self, user, single_portfolio, dummy_action
    ):
        analyzer = PortfolioManagerAnalyzer(user)

        assert analyzer.twrr is None
        assert analyzer.daily_twrr is None
        assert analyzer.monthly_twrr is None
        assert analyzer.annual_twrr is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfoliosExists_portfolioManagerAnalyzed_correctDataCalculated(
        self, mocked_timezone, user, portfolios, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
        Deposit.objects.create(
            portfolio=portfolios[0],
            issuance_nav_per_unit=100,
            issued_units=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create(
            portfolio=portfolios[0],
            redemption_nav_per_unit=110,
            redeemed_units=1,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )
        ReceivableChange.objects.create(
            total_value_change=100,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            action=dummy_action,
        )
        Withdrawal.objects.create(
            portfolio=portfolios[0],
            redemption_nav_per_unit=120,
            redeemed_units=2,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
        )
        ReceivableChange.objects.create(
            total_value_change=90,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioManagerAnalyzer(user)
        assert p.twrr == pytest.approx(0.2, abs=1e-02)

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_portfolioManagerWithMoreThanOneYearOfDataExists_analyzerCreated_AnnualTWRRCaluculatedCorrectly(
        self, mocked_timezone, portfolios, dummy_action, user
    ):
        mocked_timezone.return_value = datetime.datetime(2024, 1, 1, 12, 0, 0)
        Deposit.objects.create(
            portfolio=portfolios[0],
            issuance_nav_per_unit=1,
            issued_units=233518,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        Withdrawal.objects.create(
            portfolio=portfolios[0],
            redemption_nav_per_unit=0.5959,
            redeemed_units=16781,
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        ReceivableChange.objects.create(
            action=dummy_action,
            total_value_change=-94364,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 10, 12, 0, 0),
        )
        Withdrawal.objects.create(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2923,
            redeemed_units=72638,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        ReceivableChange.objects.create(
            total_value_change=-65801,
            portfolio=portfolios[1],
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 20, 12, 0, 0),
        )
        Withdrawal.objects.create(
            portfolio=portfolios[1],
            redemption_nav_per_unit=0.2628,
            redeemed_units=135643,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
        )
        ReceivableChange.objects.create(
            total_value_change=-2222,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            action=dummy_action,
        )

        p = PortfolioManagerAnalyzer(user)
        assert p.twrr == p.annual_twrr == pytest.approx(-0.73, abs=1e-02)

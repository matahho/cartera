import datetime
from unittest import mock

import pytest
import pytz
from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer

price_map_scenario_1 = {3: 1_062_484, 6: 992_328}
price_map_scenario_2 = {
    3: 1_062_484,
    6: 1_003_440,
}


class TestTWRR:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: (price_map_scenario_1.get(y.day, 900_000)),
    )
    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_scenario_1(self, mocked_timezone, single_portfolio, determined_security):
        """
        from scenario 1 example: https://www.investopedia.com/terms/t/time-weightedror.asp
        """
        mocked_timezone.return_value = datetime.datetime(
            2024, 1, 6, 10, 10, 10, tzinfo=pytz.utc
        )
        PortfolioPreferencesLog.objects.create(
            created=mocked_timezone(),
            stock_sale_commission_rate=0,
            portfolio=single_portfolio,
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 10, 10, 10),
            issued_units=1000,
            issuance_nav_per_unit=1000,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=1,
            total_value=900_000,
            datetime=datetime.datetime(2024, 1, 3, 7, 10, 10),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            issued_units=1000,
            datetime=datetime.datetime(2024, 1, 3, 10, 10, 10),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        analyzer.stock_sale_commission_rate = 0
        analyzer._calculate_all()

        assert analyzer.twrr == pytest.approx(0.0979, abs=1e-03)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: (price_map_scenario_2.get(y.day, 900_000)),
    )
    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_scenario_2(self, mocked_timezone, single_portfolio, determined_security):
        """
        from scenario 2 example: https://www.investopedia.com/terms/t/time-weightedror.asp
        """
        mocked_timezone.return_value = datetime.datetime(
            2024, 1, 6, 10, 10, 10, tzinfo=pytz.utc
        )
        PortfolioPreferencesLog.objects.create(
            created=mocked_timezone(),
            stock_sale_commission_rate=0,
            portfolio=single_portfolio,
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 10, 10, 10),
            issued_units=1000,
            issuance_nav_per_unit=1000,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=1,
            total_value=900_000,
            datetime=datetime.datetime(2024, 1, 3, 7, 10, 10),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=100,
            redeemed_units=1000,
            datetime=datetime.datetime(2024, 1, 3, 10, 10, 10),
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)

        assert analyzer.twrr == pytest.approx(0.0979, abs=1e-03)

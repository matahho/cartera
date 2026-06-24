import datetime
from unittest import mock

import pytest
import pytz

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.withdrawals.models import Withdrawal
from portfolios.calculation_contexts.filtered_context import (
    FilteredCalculationContext,
)
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    lambda self, x, y: 100,
)
class TestFilteredCalculationContextPortfolioAnalyzer:
    NAV_COMPONENT_FIELDS = [
        'aum',
        'aum_minus_commission',
        'balance',
        'total_nav',
        'total_nav_minus_commission',
        'units',
        'value_of_derivatives',
        'value_of_receivables',
        'value_of_stocks',
    ]
    ANALYZER_FIELDS = [
        'average_capital',
        'twrr',
        'daily_twrr',
        'monthly_twrr',
        'annual_twrr',
        'fiscal_year_twrr',
        'mwrr',
        'daily_mwrr',
        'monthly_mwrr',
        'annual_mwrr',
        'fiscal_year_mwrr',
        'gain',
        'daily_gain',
        'monthly_gain',
        'annual_gain',
        'fiscal_year_gain',
    ]

    def _assert_metric_values_match(self, left, right):
        for field in self.NAV_COMPONENT_FIELDS:
            assert getattr(left.nav_components, field) == pytest.approx(
                getattr(right.nav_components, field)
            )

        for field in self.ANALYZER_FIELDS:
            left_value = getattr(left, field)
            right_value = getattr(right, field)
            if left_value is None or right_value is None:
                assert left_value == right_value
                continue
            assert left_value == pytest.approx(right_value)

    @pytest.mark.django_db()
    def test_excludedStockExists_portfolioAnalyzedWithFilteredContext_matchesEquivalentManualWhatIfPortfolio(
        self,
        portfolios,
        determined_security,
        securities,
    ):
        source_portfolio = portfolios[0]
        expected_portfolio = portfolios[1]
        included_security = securities[0]
        target_date = datetime.date(2024, 1, 10)

        for portfolio in [source_portfolio, expected_portfolio]:
            PortfolioFiscalYear.objects.create(
                portfolio=portfolio,
                start_date=datetime.date(2024, 1, 1),
                end_date=datetime.date(2024, 12, 31),
            )

        for portfolio in [source_portfolio, expected_portfolio]:
            Deposit.objects.create_manual(
                portfolio=portfolio,
                datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
                issuance_nav_per_unit=1_000,
                issued_units=1_000,
            )
            Buy.objects.create_manual(
                portfolio=portfolio,
                security=included_security,
                volume=100,
                inoperative_price=100,
                total_value=10_000,
                datetime=datetime.datetime(2023, 2, 1, 10, 0, 0),
            )
            Deposit.objects.create_manual(
                portfolio=portfolio,
                datetime=datetime.datetime(2023, 6, 1, 10, 0, 0),
                issuance_nav_per_unit=1_000,
                issued_units=100,
            )
            Sale.objects.create_manual(
                portfolio=portfolio,
                security=included_security,
                volume=40,
                inoperative_price=110,
                total_value=4_400,
                datetime=datetime.datetime(2023, 12, 30, 10, 0, 0),
            )

        excluded_buy = Buy.objects.create_manual(
            portfolio=source_portfolio,
            security=determined_security,
            volume=3_000,
            inoperative_price=100,
            total_value=300_000,
            datetime=datetime.datetime(2024, 1, 2, 10, 0, 0),
        )
        excluded_sale = Sale.objects.create_manual(
            portfolio=source_portfolio,
            security=determined_security,
            volume=1_000,
            inoperative_price=120,
            total_value=120_000,
            datetime=datetime.datetime(2024, 1, 5, 10, 0, 0),
        )

        Withdrawal.objects.create_manual(
            portfolio=expected_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=excluded_buy.total_value,
            datetime=excluded_buy.datetime,
        )
        Deposit.objects.create_manual(
            portfolio=expected_portfolio,
            issuance_nav_per_unit=excluded_sale.total_value,
            issued_units=1,
            datetime=excluded_sale.datetime,
        )

        filtered_context = FilteredCalculationContext(
            portfolio=source_portfolio,
            target_datetime=datetime.datetime(2024, 1, 10, 23, 59, 59, tzinfo=pytz.utc),
            excluded_securities=[determined_security],
        )
        filtered_analyzer = PortfolioPerformanceAnalyzer(
            source_portfolio,
            target_date=target_date,
            calculation_context=filtered_context,
        )
        expected_analyzer = PortfolioPerformanceAnalyzer(
            expected_portfolio,
            target_date=target_date,
        )

        filtered_analyzer.calculate_all()
        expected_analyzer.calculate_all()

        self._assert_metric_values_match(filtered_analyzer, expected_analyzer)

    @pytest.mark.django_db()
    def test_excludedOptionBuyExists_portfolioAnalyzedWithFilteredContext_matchesEquivalentManualWhatIfPortfolio(
        self,
        portfolios,
        put_security_900,
    ):
        source_portfolio = portfolios[0]
        expected_portfolio = portfolios[1]
        target_date = datetime.date(2024, 1, 10)

        for portfolio in [source_portfolio, expected_portfolio]:
            Deposit.objects.create_manual(
                portfolio=portfolio,
                datetime=datetime.datetime(2024, 1, 1, 10, 0, 0),
                issuance_nav_per_unit=1_000,
                issued_units=500,
            )

        excluded_option_buy = Buy.objects.create_manual(
            portfolio=source_portfolio,
            security=put_security_900,
            volume=50,
            inoperative_price=2_000,
            total_value=100_000,
            datetime=datetime.datetime(2024, 1, 2, 10, 0, 0),
        )

        Withdrawal.objects.create_manual(
            portfolio=expected_portfolio,
            redemption_nav_per_unit=1,
            redeemed_units=excluded_option_buy.total_value,
            datetime=excluded_option_buy.datetime,
        )

        filtered_context = FilteredCalculationContext(
            portfolio=source_portfolio,
            target_datetime=datetime.datetime(2024, 1, 10, 23, 59, 59, tzinfo=pytz.utc),
            excluded_securities=[put_security_900],
        )
        filtered_analyzer = PortfolioPerformanceAnalyzer(
            source_portfolio,
            target_date=target_date,
            calculation_context=filtered_context,
        )
        expected_analyzer = PortfolioPerformanceAnalyzer(
            expected_portfolio,
            target_date=target_date,
        )

        filtered_analyzer.calculate_all()
        expected_analyzer.calculate_all()

        self._assert_metric_values_match(filtered_analyzer, expected_analyzer)

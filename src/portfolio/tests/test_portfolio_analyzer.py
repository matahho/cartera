import datetime

import pytest
from model_bakery import baker

from portfolio.portfolio_analyzer import PortfolioAnalyzer

pytest_plugins = [
    'portfolio.tests.fixtures.portfolio_fixtures',
    'accounts.tests.fixtures.user_fixtures',
    'securities.tests.fixtures.security_fixtures',
]


class TestPortfolioAnalyzer:
    @pytest.mark.django_db()
    def test_portfolioWithBalanceChanges_checkIfBalanceIsCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=10_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'balance.BalanceChange',
            change_amount=-5_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'balance.BalanceChange',
            change_amount=-1_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.balance == 4_000_000

    @pytest.mark.django_db()
    def test_portfolioWithOverallMinusBalanceChanges_checkIfBalanceIsCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'balance.BalanceChange',
            change_amount=10_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'balance.BalanceChange',
            change_amount=-5_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'balance.BalanceChange',
            change_amount=-15_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.balance == -10_000_000

    @pytest.mark.django_db()
    def test_portfolioWithUnitChanges_checkIfUnitsAreCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'units.UnitChange',
            volume_change=10,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'units.UnitChange',
            volume_change=-5,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'units.UnitChange',
            volume_change=-1,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == 4

    @pytest.mark.django_db()
    def test_portfolioWithTotalNegativeUnitChanges_checkIfUnitsAreCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'units.UnitChange',
            volume_change=10,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'units.UnitChange',
            volume_change=-5,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'units.UnitChange',
            volume_change=-10,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.units == -5

    @pytest.mark.django_db()
    def test_portfolioWithReceivableChanges_checkIfReceivablesAreCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=10_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=-5_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=1_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.receivables_total_value == 6_000_000

    @pytest.mark.django_db()
    def test_portfolioWithTotalNegativeReceivableChanges_checkIfReceivablesAreCalculatedCorrectly_allOK(
        self, single_portfolio
    ):
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=10_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        baker.make(
            'receivables.ReceivableChange',
            total_value_change=-15_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 30, 0),
        )
        baker.make(
            'receivables.ReceivableChange',
            total_value_change=1_000_000,
            portfolio=single_portfolio,
            time_of_change=datetime.datetime(2023, 1, 1, 10, 50, 0),
        )
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.receivables_total_value == -4_000_000

    @pytest.mark.django_db()
    def test_portfolioWithSecurityAggregations_checkIfSecuritiesValueIsCalculatedCorrectly_allOK(
        self, single_portfolio, securities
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
        self, single_portfolio, securities
    ):
        baker.make(
            'balance.BalanceChange', change_amount=100_000, portfolio=single_portfolio
        )
        baker.make('units.UnitChange', volume_change=1000, portfolio=single_portfolio)
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.nav_per_unit == 100
        assert analyzer.total_nav == 100_000
        assert analyzer.aum == 0

        baker.make(
            'balance.BalanceChange', change_amount=-100_000, portfolio=single_portfolio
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
        )
        security_aggregation.total_tradable_volume = 500
        security_aggregation.save()
        analyzer = PortfolioAnalyzer(single_portfolio)
        assert analyzer.nav_per_unit == 100
        assert analyzer.total_nav == 100_000
        assert analyzer.aum == 100_000

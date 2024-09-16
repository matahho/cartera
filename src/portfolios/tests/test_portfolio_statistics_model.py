import datetime

import pytest
from django.db import IntegrityError

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from portfolios.models import PortfolioStatistics
from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer


class TestPortfolioStatisticsModel:
    @pytest.mark.django_db()
    def test_portfolioStatisticsForADateAlreadyExists_createAnotherOneForTheSameDate_integrityErrorRaised(
        self, portfolio_with_change_data
    ):
        PortfolioStatistics.objects.create(
            portfolio=portfolio_with_change_data,
            date=datetime.date(2023, 1, 1),
            units=1,
            total_nav=1,
            total_nav_minus_commission=1,
            aum=1,
            aum_minus_commission=1,
            value_of_receivables=0,
        )
        with pytest.raises(IntegrityError):
            PortfolioStatistics.objects.create(
                portfolio=portfolio_with_change_data,
                date=datetime.date(2023, 1, 1),
                units=1,
                total_nav=1,
                total_nav_minus_commission=1,
                aum=1,
                aum_minus_commission=1,
                value_of_receivables=0,
            )

    @pytest.mark.django_db()
    def test_portfolioStatisticsExists_saleCommitionRateGetChanged_newStatisticGotCalculatedCorrectly(
        self, single_portfolio, determined_security
    ):
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1_000,
            issued_units=100,
            datetime=datetime.datetime(2024, 6, 28, 8, 10, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=100,
            inoperative_price=1_000,
            total_value=100_000,
            security=determined_security,
            datetime=datetime.datetime(2024, 6, 29, 8, 10, 0),
        )
        analyzer1 = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer1.gain == -880
        assert analyzer1.mwrr == -0.0088

        PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            stock_sale_commission_rate=0.9,
        )

        analyzer2 = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer2.gain == -90000
        assert analyzer2.mwrr == -0.9

    @pytest.mark.django_db()
    def test_portfolioStatisticsWithNoneValueOfStocks_tryToGetValueOfSecurities_returnedCorrectly(
        self, single_portfolio
    ):
        statistic = PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.date(2023, 1, 1),
            units=1,
            total_nav=1,
            total_nav_minus_commission=1,
            aum=1,
            aum_minus_commission=1,
            value_of_receivables=0,
            value_of_derivatives=100,
        )
        assert statistic.value_of_stocks is None
        assert statistic.value_of_securities == statistic.value_of_derivatives

    @pytest.mark.django_db()
    def test_portfolioStatisticsWithNoneValueOfDerivatives_tryToGetValueOfSecurities_returnedCorrectly(
        self, single_portfolio
    ):
        statistic = PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.date(2023, 1, 1),
            units=1,
            total_nav=1,
            total_nav_minus_commission=1,
            aum=1,
            aum_minus_commission=1,
            value_of_receivables=0,
            value_of_stocks=100,
        )
        assert statistic.value_of_derivatives is None
        assert statistic.value_of_securities == statistic.value_of_stocks

    @pytest.mark.django_db()
    def test_portfolioStatisticsWithNoneValueOfDerivativesAndStocks_tryToGetValueOfSecurities_zeroReturned(
        self, single_portfolio
    ):
        statistic = PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.date(2023, 1, 1),
            units=1,
            total_nav=1,
            total_nav_minus_commission=1,
            aum=1,
            aum_minus_commission=1,
            value_of_receivables=0,
        )
        assert statistic.value_of_derivatives is None
        assert statistic.value_of_stocks is None
        assert statistic.value_of_securities == 0

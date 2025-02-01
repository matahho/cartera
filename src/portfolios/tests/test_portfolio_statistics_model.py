import datetime

import pytest
from django.db import IntegrityError

from portfolios.models import PortfolioStatistics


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

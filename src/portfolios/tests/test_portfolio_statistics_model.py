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
            nav_per_unit=1,
            total_nav=1,
            aum=1,
            value_of_receivables=0,
        )
        with pytest.raises(IntegrityError):
            PortfolioStatistics.objects.create(
                portfolio=portfolio_with_change_data,
                date=datetime.date(2023, 1, 1),
                units=1,
                nav_per_unit=1,
                total_nav=1,
                aum=1,
                value_of_receivables=0,
            )

import datetime

import pytest

from portfolios.exceptions import (
    PortfolioFiscalYearOverlapError,
    PortfolioFiscalYearInvalidDateError,
)
from portfolios.models.fiscal_year import PortfolioFiscalYear


class TestPortfolioFiscalYearModel:
    @pytest.mark.django_db()
    def test_portfolioFiscalYearExists_newFiscalYearOveralpPartially_properErrorRaised(
        self, single_portfolio
    ):
        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=datetime.date(2020, 1, 1),
            end_date=datetime.date(2020, 3, 1),
        )
        with pytest.raises(PortfolioFiscalYearOverlapError):
            PortfolioFiscalYear.objects.create(
                portfolio=single_portfolio,
                start_date=datetime.date(2020, 2, 1),
                end_date=datetime.date(2020, 10, 1),
            )

        with pytest.raises(PortfolioFiscalYearOverlapError):
            PortfolioFiscalYear.objects.create(
                portfolio=single_portfolio,
                start_date=datetime.date(2019, 12, 1),
                end_date=datetime.date(2020, 2, 1),
            )

    @pytest.mark.django_db()
    def test_portfolioFiscalYearExists_newFiscalYearOveralpFully_properErrorRaised(
        self, single_portfolio
    ):
        PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=datetime.date(2020, 5, 1),
            end_date=datetime.date(2020, 8, 1),
        )
        with pytest.raises(PortfolioFiscalYearOverlapError):
            PortfolioFiscalYear.objects.create(
                portfolio=single_portfolio,
                start_date=datetime.date(2020, 6, 1),
                end_date=datetime.date(2020, 7, 1),
            )

        with pytest.raises(PortfolioFiscalYearOverlapError):
            PortfolioFiscalYear.objects.create(
                portfolio=single_portfolio,
                start_date=datetime.date(2020, 4, 1),
                end_date=datetime.date(2020, 9, 1),
            )

    @pytest.mark.django_db()
    def test_createFiscalYear_endDateIsSmallerThanStartDate_properErrorRaised(
        self, single_portfolio
    ):
        with pytest.raises(PortfolioFiscalYearInvalidDateError):
            PortfolioFiscalYear.objects.create(
                portfolio=single_portfolio,
                start_date=datetime.date(2023, 5, 1),
                end_date=datetime.date(2020, 8, 1),
            )

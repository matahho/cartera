import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.models.fiscal_year import PortfolioFiscalYear


class TestPortfolioFiscalYearAPI:
    def get_fiscal_year_url(self, portfolio):
        return reverse(
            'portfolios:fiscal-years', kwargs={'portfolio_uuid': portfolio.uuid}
        )

    @pytest.mark.django_db()
    def test_portfolioWithoutFiscalYearExists_callCreateAPI_portfolioFiscalYearCreatedCorrectly(
        self, single_portfolio, api_client_with_auth_header
    ):
        assert PortfolioFiscalYear.objects.count() == 0

        response = api_client_with_auth_header.post(
            self.get_fiscal_year_url(single_portfolio),
            data={
                'start_date': datetime.date(2024, 1, 1),
                'end_date': datetime.date(2024, 12, 31),
            },
        )
        assert PortfolioFiscalYear.objects.count() == 1
        fiscal_year = PortfolioFiscalYear.objects.first()
        assert fiscal_year.portfolio == single_portfolio
        assert fiscal_year.end_date == datetime.date(2024, 12, 31)
        assert fiscal_year.start_date == datetime.date(2024, 1, 1)
        assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.django_db()
    def test_someFiscalYearsExistsForAPortfolio_listAPICalled_allReturned(
        self, api_client_with_auth_header, portfolio_with_fiscal_years, snapshot
    ):
        assert PortfolioFiscalYear.objects.count() != 0
        response = api_client_with_auth_header.get(
            self.get_fiscal_year_url(portfolio_with_fiscal_years)
        )
        assert response.status_code == status.HTTP_200_OK
        response_json = response.json()
        for data in response_json:
            data.pop('uuid')

        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithFiscalYearExists_callCreateAPIByOverlappedDate_errorReturned(
        self, single_portfolio, api_client_with_auth_header, snapshot
    ):
        assert PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=datetime.date(2020, 4, 1),
            end_date=datetime.date(2020, 9, 1),
        )

        response = api_client_with_auth_header.post(
            self.get_fiscal_year_url(single_portfolio),
            data={
                'start_date': datetime.date(2020, 5, 1),
                'end_date': datetime.date(2020, 12, 1),
            },
        )
        assert PortfolioFiscalYear.objects.count() == 1
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.json())

import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.models.fiscal_year import PortfolioFiscalYear


class TestPortfolioFiscalYearAPI:
    def get_fiscal_year_url(self, portfolio):
        return reverse(
            'portfolios:fiscal-years-list', kwargs={'portfolio_uuid': portfolio.uuid}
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
    def test_someFiscalYearsExistsForAPortfolio_listAPICalled_allReturnedWithCorrectOrder(
        self, api_client_with_auth_header, portfolio_with_fiscal_years, snapshot
    ):
        assert PortfolioFiscalYear.objects.count() != 0
        PortfolioFiscalYear.objects.create(
            portfolio=portfolio_with_fiscal_years,
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2027, 12, 30),
        )
        PortfolioFiscalYear.objects.create(
            portfolio=portfolio_with_fiscal_years,
            start_date=datetime.date(1990, 1, 1),
            end_date=datetime.date(1991, 12, 30),
        )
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
        fy = PortfolioFiscalYear.objects.create(
            portfolio=single_portfolio,
            start_date=datetime.date(2020, 4, 1),
            end_date=datetime.date(2020, 9, 1),
        )

        response = api_client_with_auth_header.post(
            self.get_fiscal_year_url(single_portfolio),
            data={
                'start_date': fy.end_date,
                'end_date': fy.end_date + datetime.timedelta(days=365),
            },
        )
        assert PortfolioFiscalYear.objects.count() == 1
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_someFiscalYearsExistsForAPortfolio_destroyAPICalled_objectDestroyedSuccessfully(
        self, api_client_with_auth_header, portfolio_with_fiscal_years, snapshot
    ):
        fiscal_year = PortfolioFiscalYear.objects.filter(
            portfolio=portfolio_with_fiscal_years
        ).first()
        count_before_delete = PortfolioFiscalYear.objects.filter(
            portfolio=portfolio_with_fiscal_years
        ).count()
        assert count_before_delete > 0

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:fiscal-years-detail',
                kwargs={
                    'portfolio_uuid': portfolio_with_fiscal_years.uuid,
                    'uuid': fiscal_year.uuid,
                },
            )
        )
        assert PortfolioFiscalYear.objects.count() == count_before_delete - 1
        assert not PortfolioFiscalYear.objects.filter(uuid=fiscal_year.uuid).exists()

        assert response.status_code == status.HTTP_204_NO_CONTENT
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_someFiscalYearsExistsForAPortfolio_updateAPICalled_objectUpdatedSuccessfully(
        self, api_client_with_auth_header, portfolio_with_fiscal_years
    ):
        fiscal_year = PortfolioFiscalYear.objects.filter(
            portfolio=portfolio_with_fiscal_years
        ).first()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:fiscal-years-detail',
                kwargs={
                    'portfolio_uuid': portfolio_with_fiscal_years.uuid,
                    'uuid': fiscal_year.uuid,
                },
            ),
            data={
                'start_date': datetime.date(2026, 1, 1),
                'end_date': datetime.date(2026, 12, 31),
            },
        )

        fiscal_year.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert fiscal_year.start_date == datetime.date(2026, 1, 1)
        assert fiscal_year.end_date == datetime.date(2026, 12, 31)

    @pytest.mark.django_db()
    def test_someFiscalYearsExistsForAPortfolio_updateAPICalledWithOverlap_errorReturned(
        self, api_client_with_auth_header, portfolio_with_fiscal_years, snapshot
    ):
        fiscal_year = PortfolioFiscalYear.objects.filter(
            portfolio=portfolio_with_fiscal_years
        ).first()
        start_date_before = fiscal_year.start_date
        end_date_before = fiscal_year.end_date
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:fiscal-years-detail',
                kwargs={
                    'portfolio_uuid': portfolio_with_fiscal_years.uuid,
                    'uuid': fiscal_year.uuid,
                },
            ),
            data={
                'start_date': datetime.date(2024, 12, 30),
                'end_date': datetime.date(2026, 12, 31),
            },
        )

        fiscal_year.refresh_from_db()
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert fiscal_year.start_date == start_date_before
        assert fiscal_year.end_date == end_date_before
        assert snapshot == response.content

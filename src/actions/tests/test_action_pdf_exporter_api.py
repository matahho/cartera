import datetime
from unittest import mock
import pytest
import pytz
from rest_framework import status
from rest_framework.reverse import reverse
from django.test import override_settings


@pytest.mark.skip()
class TestActionPDFExporterAPI:
    @pytest.mark.django_db()
    def test_portfolioWithActionssExists_actionPDFExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?min_date={datetime.date(1990, 10, 10)}&max_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition') == 'attachment; '
            'filename="Portfolio-Actions-Report-from-1369-07-18-to-1409-09-19.pdf"'
        )

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_actionPDFExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        single_portfolio,
        portfolio_with_change_data,
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?min_date={datetime.date(1990, 10, 10)}&max_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_actionPDFExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + f'?min_date={datetime.date(1990, 10, 10)}&max_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithActionsExists_actionPDFExportAPICalledWithoutSpecifingDate_responseReturnedCorrectly(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 10, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition') == 'attachment; '
            'filename="Portfolio-Actions-Report-to-1402-07-09.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_actionsExists_actionPDFExportAPICalledWithoutSpecifingEndDate_ReturnedUntilToday(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2010-01-01'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition') == 'attachment; '
            'filename="Portfolio-Actions-Report-from-1388-10-11-to-1402-08-10.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_actionsExists_actionPDFExportAPICalledWithoutSpecifingStartDate_responseReturnedCorrectly(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2010-01-01'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition') == 'attachment; '
            'filename="Portfolio-Actions-Report-to-1388-10-11.pdf"'
        )

    @pytest.mark.django_db()
    @override_settings(TIME_ZONE='Asia/Tehran')
    def test_portfolioWithActionsExists_actionPDFExportAPICalled_timeZoneIsHandledCorrectly(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?min_date={datetime.date(1990, 10, 10)}&max_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_200_OK

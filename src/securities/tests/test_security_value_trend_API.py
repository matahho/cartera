from unittest import mock

import pytest
import pytz
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale

import datetime

from django.conf import settings
from dateutil.rrule import rrule, DAILY


class TestSecurityValueTrendAPI:
    @mock.patch(
        'securities.price_v2.Price.get_close_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): (
                1_000 + (date_time.day * 100)
            )
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @mock.patch(
        'securities.price_v2.Price.get_yesterday_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): 1_000
            + ((date_time.day - 1) * 100)
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @pytest.mark.django_db()
    def test_oneBuyExists_callValueTrendAPI_allOK(
        self,
        single_portfolio,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': fixed_datetime_buy.security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_close_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): (
                1_000 + (date_time.day * 100)
            )
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @mock.patch(
        'securities.price_v2.Price.get_yesterday_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): 1_000
            + ((date_time.day - 1) * 100)
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @pytest.mark.django_db()
    def test_buysAndSaleExists_callValueTrendAPI_allOK(
        self,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        Sale.objects.create_manual(
            datetime=datetime.datetime(2026, 1, 5, 12, 0, 0, tzinfo=pytz.utc),
            volume=50,
            inoperative_price=1800,
            total_value=1800 * 50,
            security=determined_security,
            portfolio=single_portfolio,
            uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd3ef',
        )
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': fixed_datetime_buy.security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_oneBuyExists_callValueTrendAPIWithoutRequiredParams_errorReturned(
        self,
        single_portfolio,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': fixed_datetime_buy.security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
            },
        )
        snapshot.assert_match(response.content)
        response.status_code = status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': fixed_datetime_buy.security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        response.status_code = status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': fixed_datetime_buy.security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        snapshot.assert_match(response.content)
        response.status_code = status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_noActionForSecurityExists_callValueTrendAPI_emptyResponseReturned(
        self,
        determined_security,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_userIsNotOwnerOfPortfolio_callValueTrendAPI_errorReturned(
        self,
        determined_security,
        single_portfolio,
        random_ass_api_client,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = random_ass_api_client.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_noGiven_callValueTrendAPIWithWrongSecurityID_errorReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': 'adsasdkjlkjlad',
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @mock.patch(
        'securities.price_v2.Price.get_close_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): (
                1_000 + (date_time.day * 100)
            )
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @mock.patch(
        'securities.price_v2.Price.get_yesterday_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): 1_000
            + ((date_time.day - 1) * 100)
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @pytest.mark.django_db()
    def test_oneBuyForStockRightSecurity_callValueTrendAPI_allOK(
        self,
        single_portfolio,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        Buy.objects.create_manual(
            datetime=datetime.datetime(2026, 1, 5, 12, 0, 0, tzinfo=pytz.utc),
            volume=100,
            inoperative_price=1800,
            total_value=1800 * 50,
            security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd3ef',
        )

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': stock_right_security_with_original_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_noGiven_callValueTrendAPIWithStartDateGreaterThanEndDate_errorReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
        determined_security,
        snapshot,
    ):
        start_date = '2026-01-21'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_valueTrendPDFExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
    ):
        start_date = '2025-01-21'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:value-trend-pdf-export',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Security-Value-Trend-Report-from-1403-11-02-to-1404-10-21.pdf"'
        )

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_valueTrendExcelExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        determined_security,
        single_portfolio,
        fixed_datetime_buy,
    ):
        start_date = '2025-01-21'
        end_date = '2026-01-11'

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:value-trend-excel-export',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': end_date,
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Security-Value-Trend-Report-from-1403-11-02-to-1404-10-21.xlsx"'
        )

import datetime
from unittest import mock

import pytest
import pytz
from dateutil.rrule import DAILY, rrule
from django.conf import settings
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale


class TestSecurityVolumeTrendAPI:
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
    def test_oneBuyExists_callVolumeTrendAPI_allOK(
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
                'portfolios:securities:volume-trend-list',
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
    def test_buysAndSaleExists_callVolumeTrendAPI_allOK(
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
        )
        Buy.objects.create_manual(
            datetime=datetime.datetime(2026, 1, 8, 12, 0, 0, tzinfo=pytz.utc),
            volume=1000,
            inoperative_price=1200,
            total_value=1200 * 100,
            security=determined_security,
            portfolio=single_portfolio,
        )
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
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
    def test_multipleBuyAndSaleExists_callVolumeTrendAPI_tradesAreAggregatedByDatetime(
        self,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        for i in range(10):
            Sale.objects.create_manual(
                datetime=datetime.datetime(2026, 1, 5, 12, 0, 0, tzinfo=pytz.utc),
                volume=5,
                inoperative_price=1800,
                total_value=1800 * 50,
                security=determined_security,
                portfolio=single_portfolio,
            )
        for i in range(10):
            Buy.objects.create_manual(
                datetime=datetime.datetime(2026, 1, 8, 12, 0, 0, tzinfo=pytz.utc),
                volume=20,
                inoperative_price=1200,
                total_value=1200 * 100,
                security=determined_security,
                portfolio=single_portfolio,
            )
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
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
        assert len(response.json()) == 3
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
    def test_allActionsExists_callVolumeTrendAPI_allOK(
        self,
        single_portfolio,
        determined_security,
        all_actions,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2023-01-06'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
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
    def test_noGiven_callVolumeTrendAPIWithoutRequiredParams_errorReturned(
        self,
        single_portfolio,
        determined_security,
        all_actions,
        api_client_with_auth_header,
        snapshot,
    ):
        start_date = '2023-01-06'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'end_date': end_date,
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': '1990-01-01',
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': start_date,
                'end_date': '1990_01/01',
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': determined_security.enigma_id,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'start_date': '2010-20-20',
                'end_date': '2020-01-01',
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_portfolioDoesNotBelongToUser_callVolumeTrendAPIWithoutRequiredParams_errorReturned(
        self,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
        random_ass_api_client,
        snapshot,
    ):
        start_date = '2023-01-06'
        end_date = '2026-01-11'
        response = random_ass_api_client.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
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
    def test_securityDoesNotExists_callVolumeTrendAPIWithoutRequiredParams_errorReturned(
        self,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
        random_ass_api_client,
        snapshot,
    ):
        start_date = '2023-01-06'
        end_date = '2026-01-11'
        response = random_ass_api_client.get(
            path=reverse(
                'portfolios:securities:volume-trend-list',
                kwargs={
                    'security_id': 'wrong_security_id',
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
    def test_portfolioWithSecuritiesExists_volumeTrendPDFExportAPICalled_correctResponseReturned(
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
                'portfolios:securities:volume-trend-pdf-export',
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
            == 'attachment; filename="Security-Volume-Trend-Report-from-1403-11-02-to-1404-10-21.pdf"'
        )

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_volumeTrendExcelExportAPICalled_correctResponseReturned(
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
                'portfolios:securities:volume-trend-excel-export',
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
            == 'attachment; filename="Security-Volume-Trend-Report-from-1403-11-02-to-1404-10-21.xlsx"'
        )

from unittest import mock

import pytest
import pytz
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale

import datetime


class TestSecurityValueTrendAPI:
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @mock.patch('securities.price_v2.Price.get_yesterday_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_oneBuyExists_callValueTrendAPI_allOK(
        self,
        mocked_yesterday_price,
        mocked_price,
        single_portfolio,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_price.side_effect = lambda sec_id, date: 1_000 + (date.day * 100)
        mocked_yesterday_price.side_effect = lambda sec_id, date: 1_000 + (
            (date.day - 1) * 100
        )
        start_date = '2026-01-01'
        end_date = '2026-01-11'
        response = api_client_with_auth_header.get(
            path=reverse(
                'portfolios:securities:value-trend',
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

    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @mock.patch('securities.price_v2.Price.get_yesterday_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_buysAndSaleExists_callValueTrendAPI_allOK(
        self,
        mocked_yesterday_price,
        mocked_price,
        single_portfolio,
        determined_security,
        fixed_datetime_buy,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_price.side_effect = lambda sec_id, date: 1_000 + (date.day * 100)
        mocked_yesterday_price.side_effect = lambda sec_id, date: 1_000 + (
            (date.day - 1) * 100
        )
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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

    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @mock.patch('securities.price_v2.Price.get_yesterday_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_oneBuyForStockRightSecurity_callValueTrendAPI_allOK(
        self,
        mocked_yesterday_price,
        mocked_price,
        single_portfolio,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_price.side_effect = lambda sec_id, date: 1_000 + (date.day * 100)
        mocked_yesterday_price.side_effect = lambda sec_id, date: 1_000 + (
            (date.day - 1) * 100
        )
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
                'portfolios:securities:value-trend',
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
                'portfolios:securities:value-trend',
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

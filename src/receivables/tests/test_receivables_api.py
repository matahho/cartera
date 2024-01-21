import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from receivables.models import Receivable, ReceivableTypeChoice


class TestReceivableAPI:
    receivables_list_url_name = 'portfolios:receivables:receivables-list'

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self, snapshot, single_portfolio, receivables, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithSomeCheckedOutReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
    ):
        receivables[0].checkout_action = dummy_action
        receivables[0].save()
        response = api_client_with_auth_header.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert len(response.json()['results']) == 10

    @pytest.mark.django_db()
    def test_userIsNotMangerOfPortfolio_receivablesListAPICalled_errorReturned(
        self, snapshot, single_portfolio, receivables, random_ass_api_client
    ):
        response = random_ass_api_client.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithNotCheckedOutFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
    ):
        receivables[0].checkout_action = dummy_action
        receivables[0].save()
        url = (
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?not_checked_out=0'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithCheckedOutFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
    ):
        receivables[0].checkout_action = dummy_action
        receivables[0].save()
        url = (
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?not_checked_out=1'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 9
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithDatetimeFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_dps_action,
        determined_security,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        Receivable.objects.create(
            datetime=target_time,
            portfolio=single_portfolio,
            amount=100,
            causal_action=dummy_dps_action,
            security=determined_security,
        )
        url = (
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2020-01-01'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_dpsActionCreated_receivablesListAPICalled_correctResponseReturned(
        self, snapshot, single_portfolio, api_client_with_auth_header, dps
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithManyReceivablesExists_receivablesListAPICalled_paginatorWorksCorrectly(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        dummy_dps_action,
        determined_security,
    ):
        baker.make(
            Receivable,
            causal_action=dummy_dps_action,
            portfolio=single_portfolio,
            security=determined_security,
            amount=10000,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            type=ReceivableTypeChoice.dps,
            _quantity=100,
        )
        response = api_client_with_auth_header.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        next_page = response.json()['next']
        response = api_client_with_auth_header.get(next_page)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

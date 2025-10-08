import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.checkouts.models import CheckoutAndDeposit
from actions.dps.models import DPS
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices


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
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=receivables[0].portfolio,
            receivable=receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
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
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithNotCheckedOutFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=receivables[0].portfolio,
            receivable=receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
        )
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
        CheckoutAndDeposit.objects.create_manual(
            portfolio=receivables[0].portfolio,
            receivable=receivables[0],
            datetime=datetime.datetime(2023, 1, 7, 13, 0, 0),
            uuid='4e1cea33-975a-4335-a1f4-8e50711d4269',
        )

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
        dummy_action,
        determined_security,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=determined_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        DPS.objects.create_manual(
            datetime=target_time,
            portfolio=single_portfolio,
            dividend_per_share=100,
            security=determined_security,
            share_count=100,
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
        dummy_action,
        determined_security,
    ):
        target_time = datetime.datetime(2023, 10, 10, 12, 0, 0)
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=determined_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        for i in range(100):
            DPS.objects.create_manual(
                datetime=target_time + datetime.timedelta(days=i),
                portfolio=single_portfolio,
                dividend_per_share=100,
                security=determined_security,
                share_count=100,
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

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithSecurityTypeFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
        determined_security,
        commodity_security,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=commodity_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        DPS.objects.create_manual(
            datetime=target_time,
            portfolio=single_portfolio,
            dividend_per_share=100,
            security=commodity_security,
            share_count=100,
        )
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=determined_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        DPS.objects.create_manual(
            datetime=target_time,
            portfolio=single_portfolio,
            dividend_per_share=100,
            security=determined_security,
            share_count=100,
        )
        url = (
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_type={SecurityTypeChoices.COMMODITY}&security_type={SecurityTypeChoices.OPTION}'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithSecurityFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
        determined_security,
        commodity_security,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=commodity_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        DPS.objects.create_manual(
            datetime=target_time,
            portfolio=single_portfolio,
            dividend_per_share=100,
            security=commodity_security,
            share_count=100,
        )
        SecurityChange.objects.create(
            datetime=target_time - datetime.timedelta(hours=1),
            security=determined_security,
            volume_change=100,
            portfolio=single_portfolio,
            action=dummy_action,
        )
        DPS.objects.create_manual(
            datetime=target_time,
            portfolio=single_portfolio,
            dividend_per_share=100,
            security=determined_security,
            share_count=100,
        )
        url = (
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={commodity_security.enigma_id}&security_type={SecurityTypeChoices.COMMODITY}'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablesListAPICalledWithDateTimeOrder_orderedResponseReturned(
        self, snapshot, single_portfolio, receivables, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.receivables_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?ordering=-datetime'
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

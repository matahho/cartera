import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse

from actions.checkouts.models import CheckoutAndDeposit
from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.models import Receivable


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


@pytest.fixture
def portfolio_manager_receivables(portfolios, determined_security):
    receivables = []
    for i in range(10):
        _stock_right_dismissal = StockRightDismissal.objects.create_manual(
            portfolio=portfolios[i // 5],
            stock_right_security=determined_security,
            dismissed_volume=100 + i,
            total_receivable_amount=(100 + i) * (100 + i),
            datetime=datetime.datetime(2023, 5, 10, 12, 0, 0)
            + datetime.timedelta(seconds=10) * i,
        )
        receivables.append(Receivable.objects.get(causal_action=_stock_right_dismissal))
    return receivables


class TestPortfolioMangerReceivableAPI:
    receivables_list_url_name = 'accounts:receivables'

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self,
        snapshot,
        portfolios,
        receivables,
        portfolio_manager_receivables,
        api_client_with_auth_header,
        dps,
    ):
        response = api_client_with_auth_header.get(
            reverse(self.receivables_list_url_name)
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert len(response.json()['results']) == 21

    @pytest.mark.django_db()
    def test_portfolioManagerWithSomeCheckedOutReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        portfolio_manager_receivables,
        api_client_with_auth_header,
        dummy_action,
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            receivable=portfolio_manager_receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
        )
        portfolio_manager_receivables[0].save()
        response = api_client_with_auth_header.get(
            reverse(self.receivables_list_url_name)
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert len(response.json()['results']) == 10

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithNotCheckedOutFilter_okResponseReturned(
        self,
        snapshot,
        receivables,
        api_client_with_auth_header,
        portfolio_manager_receivables,
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=receivables[0].portfolio,
            receivable=receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
        )

        CheckoutAndDeposit.objects.create_manual(
            portfolio=portfolio_manager_receivables[0].portfolio,
            receivable=portfolio_manager_receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='b37fdf11-e8bc-4551-a9cb-d55b4dbf3230',
        )

        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?not_checked_out=0'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 2
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithCheckedOutFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        portfolio_manager_receivables,
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=receivables[0].portfolio,
            receivable=receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
        )

        CheckoutAndDeposit.objects.create_manual(
            portfolio=portfolio_manager_receivables[0].portfolio,
            receivable=portfolio_manager_receivables[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            uuid='b37fdf11-e8bc-4551-a9cb-d55b4dbf3230',
        )
        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?not_checked_out=1'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 18
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithDatetimeFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_dps_action,
        determined_security,
        portfolio_manager_receivables,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        Receivable.objects.create(
            datetime=target_time,
            portfolio=single_portfolio,
            causal_action=dummy_dps_action,
            security=determined_security,
        )
        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?max_date=2020-01-01'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)

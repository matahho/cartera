import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from commissions.cashbacks.models import Cashback


class TestCashbackAPI:
    @pytest.mark.django_db()
    def test_noCashbackExists_tryToCreateOne_createdCorrectly(
        self, api_client_with_auth_header, single_portfolio, broker
    ):

        assert Cashback.objects.count() == 0
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:cashback-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                start_date=datetime.date(2024, 1, 1),
                end_date=datetime.date(2024, 2, 1),
                cashback_rate=0.40,
                broker_id=broker.pk,
            ),
        )
        assert response.status_code == 201
        assert Cashback.objects.count() == 1
        cashback = Cashback.objects.first()
        assert cashback.portfolio == single_portfolio
        assert float(cashback.cashback_rate) == 0.40
        assert cashback.start_date == datetime.date(2024, 1, 1)
        assert cashback.end_date == datetime.date(2024, 2, 1)

    @pytest.mark.django_db()
    def test_someCashbackExists_tryToListThem_allListedCorrectly(
        self, api_client_with_auth_header, single_portfolio, cashback, snapshot
    ):
        assert Cashback.objects.count() == 1
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:cashback-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )

        assert response.status_code == 200
        assert Cashback.objects.count() == 1
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_someCashbackExists_tryToDeleteOne_deletedCorrectly(
        self, api_client_with_auth_header, single_portfolio, cashback
    ):
        assert Cashback.objects.count() == 1
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:cashback-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'id': cashback.uuid,
                },
            )
        )

        assert response.status_code == 204
        assert Cashback.objects.count() == 0

    @pytest.mark.django_db()
    def test_someCashbackExists_anotherUserWithoutPortfolioPermissionTryToDeleteIt_notAllowed(
        self, random_ass_api_client, single_portfolio, cashback, snapshot
    ):
        assert Cashback.objects.count() == 1
        response = random_ass_api_client.delete(
            reverse(
                'portfolios:cashback-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'id': cashback.uuid,
                },
            )
        )

        assert response.status_code == 404
        assert Cashback.objects.count() == 1

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_cashbackExists_tryToCreateNewWithWithOverlap_failedToBeCreated(
        self, api_client_with_auth_header, single_portfolio, snapshot, cashback, broker
    ):
        assert Cashback.objects.count() == 1
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:cashback-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                start_date=cashback.end_date,
                end_date=cashback.end_date + datetime.timedelta(days=365),
                cashback_rate=0.40,
                broker_id=broker.pk,
            ),
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_noCashbackExists_tryToCreateOneWithInvalidDateInterval_failedToBeCreated(
        self, api_client_with_auth_header, single_portfolio, snapshot, broker
    ):

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:cashback-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                start_date=datetime.date(2020, 11, 1),
                end_date=datetime.date(1900, 11, 1),
                cashback_rate=0.40,
                broker_id=broker.pk,
            ),
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.json())
        assert Cashback.objects.count() == 0

    @pytest.mark.django_db()
    def test_cashbackExists_tryToCreateNewWithWithOverlapWithDifferentBroker_createdCorrectly(
        self, api_client_with_auth_header, single_portfolio, snapshot, cashback, brokers
    ):
        assert Cashback.objects.count() == 1
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:cashback-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                start_date=datetime.date(2026, 11, 1),
                end_date=datetime.date(2027, 11, 1),
                cashback_rate=0.40,
                broker_id=brokers[-1].pk,
            ),
        )

        assert response.status_code == status.HTTP_201_CREATED

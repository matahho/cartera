import pytest
from rest_framework.reverse import reverse

from brokers.models import Broker
from brokers.models.broker import BrokerOMSChoice


class TestBrokerAPI:
    @pytest.mark.django_db()
    def test_someBrokerExists_listAPICalled_allListedCorrectly(
        self, brokers, api_client_with_auth_header, snapshot, broker_without_oms
    ):
        response = api_client_with_auth_header.get(
            reverse('brokers:brokers-list'),
        )
        assert response.status_code == 200
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_someBrokerWithOMSExists_listBrokersWithHasOMSFilterIsCalled_responseIsFilteredCorrectly(
        self, api_client_with_auth_header, snapshot, broker_without_oms, broker
    ):
        response = api_client_with_auth_header.get(
            reverse('brokers:brokers-list'),
            data={'has_oms': True},
        )

        assert response.status_code == 200
        assert len(response.json()) == 1
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_brokerWithoutNameExists_listAPICalled_brokersWithoutNameAreExcludedCorrectly(
        self, broker, api_client_with_auth_header, snapshot
    ):
        Broker.objects.create(
            name=None,
            uuid='f75b3bfc-3c98-4719-9a6e-5d2a4e65df00',
            csd_code='NULL_NAME',
            oms=BrokerOMSChoice.SAHRA,
        )
        Broker.objects.create(
            name='',
            uuid='9d9b302c-cf29-4f95-8ec4-6bf9f935178d',
            csd_code='BLANK_NAME',
            oms=BrokerOMSChoice.SAHRA,
        )

        response = api_client_with_auth_header.get(
            reverse('brokers:brokers-list'),
        )
        assert response.status_code == 200
        assert len(response.json()) == 1
        snapshot.assert_match(response.json())

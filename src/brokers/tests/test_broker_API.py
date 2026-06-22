import pytest
from rest_framework.reverse import reverse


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

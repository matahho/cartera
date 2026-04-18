import pytest
from rest_framework.reverse import reverse


class TestBrokerAPI:
    @pytest.mark.django_db()
    def test_someBrokerExists_listAPICalled_allListedCorrectly(
        self, brokers, api_client_with_auth_header, snapshot
    ):
        response = api_client_with_auth_header.get(
            reverse('brokers:brokers-list'),
        )
        assert response.status_code == 200
        snapshot.assert_match(response.json())

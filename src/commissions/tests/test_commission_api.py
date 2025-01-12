import pytest
from rest_framework.reverse import reverse


class TestTradeCommissionsAPI:
    commissions_list_url_name = 'commissions:commission-list'
    commissions_detail_url_name = 'commissions:commission-detail'

    @pytest.mark.django_db
    def test_listOfTradeCommissionsExists_listAPICalled_correctResponseReturned(
        self, api_client_with_auth_header, snapshot, commissions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.commissions_list_url_name,
            )
        )
        response_json = response.json()
        for commission in response_json['results']:
            commission.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db
    def test_listOfTradeCommissionsExists_retrieveAPICalled_theProperTradeCommisionReturned(
        self, api_client_with_auth_header, snapshot, commissions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.commissions_detail_url_name,
                kwargs={
                    'id': commissions[2].id,
                },
            )
        )

        snapshot.assert_match(response.json())

    @pytest.mark.django_db
    def test_listOfTradeCommissionsExists_retrieveAPICalledWithWrongID_noCommisionReturned(
        self, api_client_with_auth_header, commissions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                self.commissions_detail_url_name,
                kwargs={
                    'id': 'random-wrong-id',
                },
            )
        )
        assert response.status_code == 404

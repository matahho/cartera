import pytest
from rest_framework.reverse import reverse


class TestNotificationsAPI:
    notifications_url_name = 'accounts:notifications:list'

    @pytest.mark.django_db
    def test_notificationsExists_listAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        response = api_client_with_auth_header.get(reverse(self.notifications_url_name))
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_userIsNotOwnerOfNotifications_listAPICalled_emptyResponseReturned(
        self, random_ass_api_client, snapshot, notifications_of_multiple_portfolios
    ):
        response = random_ass_api_client.get(reverse(self.notifications_url_name))
        snapshot.assert_match(response.content)

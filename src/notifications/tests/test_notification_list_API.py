import datetime

import pytest
from rest_framework.reverse import reverse


class TestNotificationsAPI:
    notifications_url_name = 'accounts:notifications:notifications-list'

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

    @pytest.mark.django_db
    def test_notificationsExists_listAPICalledWithTimeFilter_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        notifications_of_multiple_portfolios[0].created = datetime.datetime(
            1980, 10, 10, 10, 10, 10
        )
        notifications_of_multiple_portfolios[0].save()

        notifications_of_multiple_portfolios[1].created = datetime.datetime(
            2100, 10, 10, 10, 10, 10
        )
        notifications_of_multiple_portfolios[1].save()
        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name), data={'start_date': '2100-10-10'}
        )
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name), data={'end_date': '1980-10-10'}
        )
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_notificationsExists_listAPICalledWithPortfolioFilter_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name),
            data={
                'portfolio_id': notifications_of_multiple_portfolios[0].portfolio.uuid
            },
        )
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_notificationsExists_listAPICalledWithUnreadFilter_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        notifications_of_multiple_portfolios[0].read_at = datetime.datetime(
            2024, 1, 1, 10, 10, 10
        )
        notifications_of_multiple_portfolios[0].save()
        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name),
            data={'unread_only': 'true'},
        )
        assert len(response.json()['results']) == 4
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name),
            data={'unread_only': 'false'},
        )
        assert len(response.json()['results']) == 5
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse(self.notifications_url_name),
        )
        assert len(response.json()['results']) == 5
        snapshot.assert_match(response.content)

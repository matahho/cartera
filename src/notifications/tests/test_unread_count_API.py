import datetime

import pytest
from rest_framework.reverse import reverse


class TestUnreadNotificationsCountAPI:
    unread_count_url_name = 'accounts:notifications:notifications-unread-count'

    @pytest.mark.django_db
    def test_notificationsExists_unreadAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        notifications_of_multiple_portfolios[0].read_at = datetime.datetime(
            2024, 1, 1, 10, 10, 10
        )
        notifications_of_multiple_portfolios[0].save()
        response = api_client_with_auth_header.get(reverse(self.unread_count_url_name))
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_notificationsExists_unreadAPICalledWithPortfolioFilter_correctResponseReturned(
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
            reverse(self.unread_count_url_name),
            data={'portfolio_id': notifications_of_multiple_portfolios[0].id},
        )
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse(self.unread_count_url_name),
            data={'portfolio_id': notifications_of_multiple_portfolios[1].id},
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_notificationsExists_unreadAPICalledWithDateFilter_correctResponseReturned(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        notifications_of_multiple_portfolios[0].created = datetime.datetime(
            2100, 1, 1, 10, 10, 10
        )
        notifications_of_multiple_portfolios[0].save()
        response = api_client_with_auth_header.get(
            reverse(self.unread_count_url_name),
            data={'start_date': '2100-01-01'},
        )
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse(self.unread_count_url_name),
            data={'end_date': '2100-10-10'},
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_notificationsExists_unreadAPICalledWithUnreadFilter_filterIsIgnored(
        self,
        api_client_with_auth_header,
        snapshot,
        notifications_of_multiple_portfolios,
    ):
        response = api_client_with_auth_header.get(
            reverse(self.unread_count_url_name),
            data={'unread_only': 'false'},
        )
        snapshot.assert_match(response.content)

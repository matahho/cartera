import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from notifications.models import PortfolioNotification


def mocked_timezone():
    return datetime.datetime(2024, 10, 10, 10, 10, 10, 10)


@mock.patch('notifications.api.v1.views.timezone.now', mocked_timezone)
class TestReadNotificationAPI:
    multiple_read_url_name = 'accounts:notifications:notifications-read-all'

    @staticmethod
    def get_single_read_url(notification_id):
        return reverse(
            'accounts:notifications:notifications-detail',
            kwargs={'uuid': notification_id},
        )

    @pytest.mark.django_db()
    def test_unReadNotificationExists_readSingleNotification_notificationRead(
        self, notification, api_client_with_auth_header, snapshot
    ):
        response = api_client_with_auth_header.patch(
            self.get_single_read_url(notification.id)
        )
        notification.refresh_from_db()
        snapshot.assert_match(response.content)
        assert notification.read_at is not None

    @pytest.mark.django_db()
    def test_unReadNotificationExists_readSingleNotificationWithData_dataIgnored(
        self, notification, api_client_with_auth_header, snapshot
    ):
        before_message = notification.message
        response = api_client_with_auth_header.patch(
            self.get_single_read_url(notification.id), data={'message': 'hello'}
        )
        notification.refresh_from_db()
        snapshot.assert_match(response.content)
        assert notification.read_at is not None
        assert notification.message == before_message

    @pytest.mark.django_db()
    def test_unReadNotificationExists_readSingleNotificationWithPut_methodNotAllowed(
        self, notification, api_client_with_auth_header, snapshot
    ):
        before_message = notification.message
        response = api_client_with_auth_header.put(
            self.get_single_read_url(notification.id), data={'message': 'hello'}
        )
        notification.refresh_from_db()

        snapshot.assert_match(response.content)
        assert notification.read_at is None
        assert notification.message == before_message
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @pytest.mark.django_db()
    def test_userIsNotOwnerOfNotification_readSingleNotification_errorReturned(
        self, notification, random_ass_api_client_and_his_portfolio, snapshot
    ):
        client = random_ass_api_client_and_his_portfolio['api_client']
        response = client.patch(self.get_single_read_url(notification.id))
        snapshot.assert_match(response.content)
        notification.refresh_from_db()
        assert notification.read_at is None

    @pytest.mark.django_db()
    def test_multipleNotificationsExists_readMultipleNotificationsByPortfolioFilter_notificationsRead(
        self,
        notifications_of_multiple_portfolios,
        api_client_with_auth_header,
        portfolios,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(self.multiple_read_url_name)
            + f'?portfolio_id={portfolios[0].uuid}',
        )
        assert PortfolioNotification.objects.filter(read_at__isnull=True).count() == 4
        assert PortfolioNotification.objects.filter(read_at__isnull=False).count() == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_multipleNotificationsExists_readMultipleNotificationsByDateFilter_notificationsRead(
        self,
        notifications_of_multiple_portfolios,
        api_client_with_auth_header,
        portfolios,
        snapshot,
    ):
        notifications_of_multiple_portfolios[0].created = datetime.datetime(
            2100, 1, 1, 12, 0, 0
        )
        notifications_of_multiple_portfolios[0].save()
        response = api_client_with_auth_header.post(
            reverse(self.multiple_read_url_name) + '?start_date=2100-01-01',
        )
        assert PortfolioNotification.objects.filter(read_at__isnull=True).count() == 4
        assert PortfolioNotification.objects.filter(read_at__isnull=False).count() == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_multipleNotificationsExists_readAllNotifications_notificationsRead(
        self,
        notifications_of_multiple_portfolios,
        api_client_with_auth_header,
        portfolios,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(self.multiple_read_url_name)
        )
        assert PortfolioNotification.objects.filter(read_at__isnull=True).count() == 0
        assert PortfolioNotification.objects.filter(read_at__isnull=False).count() == 5
        snapshot.assert_match(response.content)

import datetime
from unittest import mock

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from notifications.models import PortfolioNotification


def mocked_timezone():
    return datetime.datetime(2024, 10, 10, 10, 10, 10, 10)


@mock.patch('notifications.api.v1.views.timezone.now', mocked_timezone)
class TestReadNotificationAPI:
    multiple_read_url_name = 'accounts:notifications:multi-read'

    @staticmethod
    def get_single_read_url(notification_id):
        return reverse('accounts:notifications:read', kwargs={'uuid': notification_id})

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
    def test_multipleNotificationsExists_readMultipleNotifications_notificationsRead(
        self,
        notifications_of_multiple_portfolios,
        api_client_with_auth_header,
        snapshot,
    ):
        notification_count = len(notifications_of_multiple_portfolios)
        number_to_read = notification_count // 2
        ids_to_read = [
            item.id for item in notifications_of_multiple_portfolios[:number_to_read]
        ]
        remaining_ids = [
            item.id for item in notifications_of_multiple_portfolios[number_to_read:]
        ]
        assert len(ids_to_read) + len(remaining_ids) == notification_count
        response = api_client_with_auth_header.post(
            reverse(self.multiple_read_url_name), data={'notification_ids': ids_to_read}
        )
        assert PortfolioNotification.objects.filter(
            read_at__isnull=True
        ).count() == len(remaining_ids)
        assert PortfolioNotification.objects.filter(
            read_at__isnull=False
        ).count() == len(ids_to_read)
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_userNotOwningAllNotifications_readMultipleNotifications_errorReturned(
        self,
        notifications_of_multiple_portfolios,
        api_client_with_auth_header,
        snapshot,
    ):
        new_user = baker.make('accounts.User')
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=new_user)
        new_notification = baker.make(
            'notifications.PortfolioNotification', portfolio=new_portfolio
        )
        notif_ids = [item.id for item in notifications_of_multiple_portfolios]
        response = api_client_with_auth_header.post(
            reverse(self.multiple_read_url_name),
            data={'notification_ids': notif_ids + [new_notification.id]},
        )
        assert PortfolioNotification.objects.filter(read_at__isnull=False).count() == 0
        snapshot.assert_match(response.content)

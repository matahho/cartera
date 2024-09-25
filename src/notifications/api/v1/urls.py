from django.urls import path

from notifications.api.v1.views import (
    MarkAsReadAPIView,
    MarkMultipleAsReadAPIView,
    NotificationListView,
    UnreadNotificationsCountAPIView,
)

app_name = 'v1.notifications'

urlpatterns = [
    path('multi-read/', MarkMultipleAsReadAPIView.as_view(), name='multi-read'),
    path(
        '<uuid:uuid>/read/',
        MarkAsReadAPIView.as_view(),
        name='read',
    ),
    path(
        'unread-count/', UnreadNotificationsCountAPIView.as_view(), name='unread-count'
    ),
    path('', NotificationListView.as_view(), name='list'),
]

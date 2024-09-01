from django.urls import path

from notifications.api.v1.views import (
    MarkAsReadAPIView,
    MarkMultipleAsReadAPIView,
    NotificationListView,
)

app_name = 'v1.notifications'

urlpatterns = [
    path('multi-read/', MarkMultipleAsReadAPIView.as_view(), name='multi-read'),
    path(
        '<uuid:uuid>/read/',
        MarkAsReadAPIView.as_view(),
        name='read',
    ),
    path('', NotificationListView.as_view(), name='list'),
]

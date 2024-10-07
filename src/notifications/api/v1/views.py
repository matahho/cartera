from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from core.paginators import CarteraPageNumberPagination
from notifications.api.filters import (
    NotificationFilterSet,
)
from notifications.api.v1.serializers import (
    NotificationSerializer,
    PortfolioManagerUnreadNotificationCountSerializer,
)
from notifications.models import PortfolioNotification


class NotificationViewSet(
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet,
):
    serializer_class = NotificationSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = NotificationFilterSet
    queryset = PortfolioNotification.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'uuid'

    def get_queryset(self):
        return PortfolioNotification.objects.filter(
            portfolio__portfolio_manager=self.request.user
        ).order_by('-created')

    @action(detail=False, url_name='read-all', methods=['post'], url_path='read-all')
    def read_all(self, request, *args, **kwargs):
        notifications = self.filter_queryset(self.get_queryset())
        updated_count = notifications.update(read_at=timezone.now())
        data = {'updated_count': updated_count}
        return Response(data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        notification = self.get_object()
        notification.read_at = timezone.now()
        notification.save(update_fields=['read_at'])
        return Response(self.get_serializer(notification).data)

    @action(
        serializer_class=PortfolioManagerUnreadNotificationCountSerializer,
        detail=False,
        url_name='unread-count',
        url_path='unread-count',
    )
    def unread_count(self, request, *args, **kwargs):
        queryset = self.filter_queryset(
            self.get_queryset().filter(read_at__isnull=True)
        )
        serializer = self.get_serializer(data={'count': queryset.count()})
        serializer.is_valid(raise_exception=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from core.paginators import CarteraPageNumberPagination
from notifications.api.permissions import NotificationMotificationPermission
from notifications.api.v1.serializers import (
    NotificationSerializer,
    MarkMultipleAsReadSerializer,
)
from notifications.models import PortfolioNotification


class MarkAsReadAPIView(generics.GenericAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [NotificationMotificationPermission]
    queryset = PortfolioNotification.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'uuid'

    def patch(self, request, *args, **kwargs):
        notification = self.get_object()
        notification.read_at = timezone.now()
        notification.save(update_fields=['read_at'])
        return Response(self.get_serializer(notification).data)


class MarkMultipleAsReadAPIView(generics.CreateAPIView):
    serializer_class = MarkMultipleAsReadSerializer

    def perform_create(self, serializer):
        notification_ids = serializer.data['notification_ids']
        notifications = PortfolioNotification.objects.filter(
            portfolio__portfolio_manager=self.request.user,
            id__in=notification_ids,
        )
        if len(notification_ids) != len(notifications):
            raise ValidationError(_('Wrong Notification IDs'))
        notifications.update(read_at=timezone.now())


class NotificationListView(ListAPIView):
    serializer_class = NotificationSerializer
    pagination_class = CarteraPageNumberPagination

    def get_queryset(self):
        return PortfolioNotification.objects.filter(
            portfolio__portfolio_manager=self.request.user
        ).order_by('-created')

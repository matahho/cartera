from rest_framework import serializers

from notifications.models import PortfolioNotification
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class NotificationSerializer(serializers.ModelSerializer):
    portfolio = PortfolioMinimalSerializer(read_only=True)

    class Meta:
        model = PortfolioNotification
        fields = ['id', 'message', 'read_at', 'portfolio']


class MarkMultipleAsReadSerializer(serializers.Serializer):
    notification_ids = serializers.ListField(child=serializers.CharField())

    class Meta:
        fields = ('notification_ids',)


class PortfolioManagerUnreadNotificationCountSerializer(serializers.Serializer):
    count = serializers.IntegerField()

    class Meta:
        fields = ('count',)

from rest_framework import serializers

from notifications.models import UserNotification
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class NotificationSerializer(serializers.ModelSerializer):
    portfolio = PortfolioMinimalSerializer(read_only=True)

    class Meta:
        model = UserNotification
        fields = ['id', 'content', 'read_at', 'portfolio', 'created']


class PortfolioManagerUnreadNotificationCountSerializer(serializers.Serializer):
    count = serializers.IntegerField()

    class Meta:
        fields = ('count',)

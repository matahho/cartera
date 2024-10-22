from django.conf import settings
from django.utils import translation
from django.utils.translation import gettext as _
from rest_framework import serializers

from notifications.models import PortfolioNotification
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class NotificationSerializer(serializers.ModelSerializer):
    portfolio = PortfolioMinimalSerializer(read_only=True)
    content = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioNotification
        fields = ['id', 'content', 'read_at', 'portfolio', 'created']

    @translation.override(settings.DESCRIPTION_LANGUAGE_CODE)
    def get_content(self, obj):
        return _(obj.content)


class PortfolioManagerUnreadNotificationCountSerializer(serializers.Serializer):
    count = serializers.IntegerField()

    class Meta:
        fields = ('count',)

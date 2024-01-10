from rest_framework import serializers

from receivables.models import Receivable
from securities.api.v1.serializers import SecurityMinimalSerializer


class ReceivableSerializer(serializers.ModelSerializer):
    security = SecurityMinimalSerializer()
    is_checked_out = serializers.SerializerMethodField()

    class Meta:
        model = Receivable
        fields = ('datetime', 'type', 'security', 'amount', 'is_checked_out')

    def get_is_checked_out(self, obj) -> bool:
        return obj.checkout_action is not None

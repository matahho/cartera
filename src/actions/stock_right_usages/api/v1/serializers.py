from rest_framework import serializers

from actions.serializers import (
    ManualActionModelSerializer,
    ManualActionWithMeetingSideEffectModelSerializer,
)
from actions.stock_right_usages.models import StockRightUsage
from actions.tasks import reapply_meetings_task
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security
from securities.utils import (
    get_original_security_of_a_stock_right,
    validate_stock_right_security_id,
)


class StockRightUsageSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    stock_right_security_id = serializers.CharField(
        source='stock_right_security.enigma_id', write_only=True
    )
    original_security_id = serializers.CharField(
        source='original_security.enigma_id', write_only=True
    )
    original_security = SecurityMinimalSerializer(read_only=True)
    stock_right_security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = StockRightUsage
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )


class StockRightUsageCreateSerializer(ManualActionModelSerializer):
    stock_right_security = SecurityMinimalSerializer(read_only=True)
    original_security = SecurityMinimalSerializer(read_only=True)
    stock_right_security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = StockRightUsage
        fields = (
            'used_volume',
            'stock_right_security',
            'datetime',
            'original_security',
            'stock_right_security_id',
            'portfolio',
        )

    def validate_stock_right_security_id(self, value):
        validate_stock_right_security_id(value)
        return value

    def create(self, validated_data):
        security_id = validated_data.pop('stock_right_security_id')
        stock_right_security = Security.objects.get(enigma_id=security_id)
        validated_data['stock_right_security'] = stock_right_security
        original_security = get_original_security_of_a_stock_right(stock_right_security)
        validated_data['original_security'] = original_security
        instance = super().create(validated_data)
        reapply_meetings_task.delay(instance.id)
        return instance


class StockRightUsageUpdateSerializer(ManualActionModelSerializer):
    stock_right_security = SecurityMinimalSerializer(read_only=True)
    original_security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = StockRightUsage
        fields = (
            'used_volume',
            'stock_right_security',
            'datetime',
            'original_security',
        )

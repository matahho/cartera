from rest_framework import serializers

from actions.serializers import ManualActionModelSerializer
from actions.stock_right_dismissals.models import StockRightDismissal
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.utils import validate_stock_right_security_id


class StockRightDismissalSerializer(ManualActionModelSerializer):
    stock_right_security_id = serializers.CharField(
        source='stock_right_security.enigma_id', write_only=True
    )
    stock_right_security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = StockRightDismissal
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )


class StockRightDismissalCreateSerializer(ManualActionModelSerializer):
    stock_right_security = SecurityMinimalSerializer(read_only=True)
    stock_right_security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = StockRightDismissal
        fields = (
            'dismissed_volume',
            'receivable_amount_per_share',
            'stock_right_security',
            'datetime',
            'stock_right_security_id',
            'portfolio',
        )

    def validate_stock_right_security_id(self, value):
        stock_right_security = validate_stock_right_security_id(value)
        return stock_right_security.id


class StockRightDismissalUpdateSerializer(ManualActionModelSerializer):
    stock_right_security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = StockRightDismissal
        fields = (
            'dismissed_volume',
            'receivable_amount_per_share',
            'stock_right_security',
            'datetime',
        )

    def validate_stock_right_security_id(self, value):
        stock_right_security = validate_stock_right_security_id(value)
        return stock_right_security.id

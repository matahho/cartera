from rest_framework import serializers

from actions.api.v1.serializers.general_action_serializers import (
    ACTION_SERIALIZER_MAP,
)
from actions.models import BaseAction
from actions.api.description_visitor import DescriptionActionVisitor
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class GeneralPortfolioManagerActionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True, source='uuid')
    portfolio = PortfolioMinimalSerializer(read_only=True)
    details = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()
    balance_change = serializers.IntegerField(read_only=True)

    class Meta:
        model = BaseAction
        fields = [
            'action_type',
            'datetime',
            'id',
            'details',
            'description',
            'portfolio',
            'balance_change',
            'remaining_balance',
        ]

    def get_details(self, obj: BaseAction) -> dict:
        ActionSerializer = ACTION_SERIALIZER_MAP[obj.action_type]
        subclass_instance = obj.get_subclass_related_instance()
        data = ActionSerializer(subclass_instance).data
        data.pop('datetime', None)
        data.pop('uuid', None)
        return data

    def get_description(self, obj) -> str:
        visitor = DescriptionActionVisitor()
        return obj.accept(visitor)

    def get_remaining_balance(self, obj) -> int:
        return None  # Populated outside

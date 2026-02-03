from rest_framework import serializers
from rest_framework.generics import get_object_or_404
from actions.cost_amendments.models import CostAmendment
from actions.serializers import ManualActionModelSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class CostAmendmentCreateSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = CostAmendment
        fields = [
            'portfolio',
            'change_amount',
            'security_id',
            'datetime',
            'security',
        ]
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = get_object_or_404(Security, enigma_id=value)
        return security.id


class CostAmendmentUpdateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = CostAmendment
        fields = [
            'uuid',
            'change_amount',
            'datetime',
            'security',
        ]
        read_only_fields = ['uuid']

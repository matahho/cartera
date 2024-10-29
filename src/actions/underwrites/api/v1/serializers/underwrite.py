from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.serializers import ManualActionModelSerializer
from actions.underwrites.models import Underwrite
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class UnderwriteSerializer(ManualActionModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security_id = serializers.CharField(write_only=True)
    security = SecurityMinimalSerializer(read_only=True)
    underlying_asset_id = serializers.CharField(write_only=True)
    underlying_asset = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = Underwrite
        fields = [
            'portfolio',
            'datetime',
            'total_value',
            'volume',
            'inoperative_price',
            'security_id',
            'security',
            'underlying_asset',
            'underlying_asset_id',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def validate_underlying_asset_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id


class UnderwriteUpdateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    underlying_asset = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = Underwrite
        fields = [
            'uuid',
            'inoperative_price',
            'total_value',
            'volume',
            'datetime',
            'security',
            'underlying_asset',
        ]
        read_only_fields = ['uuid']

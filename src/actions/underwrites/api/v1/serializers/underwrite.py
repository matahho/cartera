from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.serializers import ManualActionModelSerializer
from actions.underwrites.models import UnderwriteConversion
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class UnderwriteConversionSerializer(ManualActionModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    underwrite_security_id = serializers.CharField(write_only=True)
    underwrite_security = SecurityMinimalSerializer(read_only=True)
    underlying_asset_id = serializers.CharField(write_only=True)
    underlying_asset = SecurityMinimalSerializer(read_only=True)
    volume = serializers.IntegerField()

    class Meta:
        model = UnderwriteConversion
        fields = [
            'portfolio',
            'datetime',
            'volume',
            'underwrite_security_id',
            'underwrite_security',
            'underlying_asset',
            'underlying_asset_id',
        ]

    def validate_underwrite_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def validate_underlying_asset_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

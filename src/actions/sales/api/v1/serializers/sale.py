from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.sales.models import Sale
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.models import Security


class SaleSerializer(serializers.ModelSerializer):
    security_id = serializers.CharField()
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = Sale
        fields = [
            'uuid',
            'price',
            'volume',
            'security_id',
            'datetime',
            'portfolio',
        ]
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret.update({'security_id': instance.security.enigma_id})

        return ret

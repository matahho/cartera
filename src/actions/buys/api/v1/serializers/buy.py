from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.buys.models import Buy
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class BuySerializer(serializers.ModelSerializer):
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = Buy
        fields = [
            'portfolio',
            'uuid',
            'price',
            'volume',
            'security_id',
            'datetime',
            'security',
        ]
        read_only_fields = ['uuid', 'security']

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret.update({'security_id': instance.security.enigma_id})

        return ret

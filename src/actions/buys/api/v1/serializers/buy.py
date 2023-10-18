from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from actions.buys.models import Buy
from securities.models import Security


class BuySerializer(serializers.ModelSerializer):
    security_id = serializers.CharField()

    class Meta:
        model = Buy
        fields = [
            'uuid',
            'price',
            'volume',
            'security_id',
            'datetime',
        ]
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def save(self, **kwargs):
        super().save(
            portfolio=self.context['request'].portfolio,
        )

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret.update({'security_id': instance.security.enigma_id})

        return ret

from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from actions.deposits.api.v1.serializers.deposit import DepositSerializer
from actions.security_deposits.api.v1.serializers import SecurityDepositCreateSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault
from rest_framework.exceptions import ValidationError
from django.db import transaction


class SecurityDepositDataSerializer(serializers.Serializer):
    security_id = serializers.CharField()
    deposit_price = serializers.IntegerField()
    deposit_volume = serializers.IntegerField()
    total_paid_amount = serializers.IntegerField()

    class Meta:
        fields = [
            'total_paid_amount',
            'deposit_volume',
            'security_id',
            'deposit_price',
        ]


class BulkDepositSerializer(serializers.Serializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    datetime = serializers.DateTimeField()
    issuance_nav_per_unit = serializers.IntegerField()
    cash_deposit = serializers.IntegerField(required=False, allow_null=True)
    security_deposits = SecurityDepositDataSerializer(
        many=True, required=False, allow_null=True, allow_empty=True
    )

    class Meta:
        fields = [
            'portfolio',
            'datetime',
            'issuance_nav_per_unit',
            'cash_deposit',
            'security_deposits',
        ]

    def validate_issuance_nav_per_unit(self, value):
        if value == 0:
            raise ValidationError(_('Issuance NAV per unit must not be zero.'))
        return value

    def validate(self, attrs):
        attrs = super().validate(attrs)
        cash_deposit = attrs.get('cash_deposit')
        security_deposits = attrs.get('security_deposits')
        if not cash_deposit and not security_deposits:
            raise ValidationError(
                _(
                    'At least one of the cash deposit or security deposits must be filled.'
                )
            )
        return attrs

    def create(self, validated_data):
        with transaction.atomic():
            self.create_security_deposits(validated_data)
            self.create_deposit(validated_data)
        return validated_data

    def create_security_deposits(self, validated_data):
        if (
            'security_deposits' in validated_data
            and validated_data['security_deposits']
        ):
            security_deposits_data = validated_data['security_deposits']

            common_fields = {
                'portfolio': validated_data['portfolio'],
                'datetime': validated_data['datetime'],
                'issuance_nav_per_unit': validated_data['issuance_nav_per_unit'],
            }

            security_deposits = []
            for security_deposit_data in security_deposits_data:
                security_deposit_data.update(common_fields)
                security_deposits.append(security_deposit_data)

            serializer = SecurityDepositCreateSerializer(
                data=security_deposits, many=True, context=self.context
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()

    def create_deposit(self, validated_data):
        if 'cash_deposit' in validated_data and validated_data['cash_deposit']:
            deposit_data = {
                'datetime': validated_data['datetime'],
                'portfolio': validated_data['portfolio'],
                'issuance_nav_per_unit': validated_data['issuance_nav_per_unit'],
                'issued_units': (
                    validated_data['cash_deposit']
                    / validated_data['issuance_nav_per_unit']
                ),
            }
            serializer = DepositSerializer(data=deposit_data, context=self.context)
            serializer.is_valid(raise_exception=True)
            serializer.save()

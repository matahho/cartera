import datetime

from django.db import transaction
from rest_framework import serializers

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from receivables.api.exceptions import AlreadyCheckedOutError
from receivables.models import Receivable
from receivables.visitors import ReceivableActionVisitor
from securities.api.v1.serializers import SecurityMinimalSerializer


def get_payday_of_receivable(receivable):
    causal_action_child_class = receivable.causal_action.get_subclass_instance()
    if (
        hasattr(causal_action_child_class, 'payday')
        and causal_action_child_class.payday is not None
    ):
        return datetime.datetime.combine(
            causal_action_child_class.payday, datetime.time(12, 0, 0)
        )
    return causal_action_child_class.datetime


class ReceivableShareCountAndAmountPerShareMixin(serializers.Serializer):
    amount_per_share = serializers.SerializerMethodField()
    share_count = serializers.SerializerMethodField()

    def get_amount_per_share(self, receivable):
        self._setup_visitor(receivable)
        return receivable.visitor.amount_per_share

    def get_share_count(self, receivable):
        self._setup_visitor(receivable)
        return receivable.visitor.share_count

    def _setup_visitor(self, receivable):
        if hasattr(receivable, 'visitor') and receivable.visitor is not None:
            return
        receivable.visitor = ReceivableActionVisitor()
        receivable.causal_action.accept(receivable.visitor)


class ReceivableSerializer(
    serializers.ModelSerializer, ReceivableShareCountAndAmountPerShareMixin
):
    security = SecurityMinimalSerializer()
    is_checked_out = serializers.SerializerMethodField()
    checkout_datetime = serializers.SerializerMethodField()
    portfolio = PortfolioMinimalSerializer(read_only=True, required=False)

    class Meta:
        model = Receivable
        fields = (
            'datetime',
            'type',
            'security',
            'amount',
            'is_checked_out',
            'id',
            'checkout_datetime',
            'portfolio',
            'amount_per_share',
            'share_count',
        )

    def get_is_checked_out(self, obj) -> bool:
        return obj.checkout_action is not None

    def get_checkout_datetime(self, obj) -> str:
        return obj.checkout_action.datetime if obj.checkout_action is not None else None


class CheckoutReceivableAndDepositSerializer(
    serializers.ModelSerializer, ReceivableShareCountAndAmountPerShareMixin
):
    is_checked_out = serializers.SerializerMethodField()
    security = SecurityMinimalSerializer(read_only=True)
    checkout_datetime = serializers.SerializerMethodField()
    portfolio = PortfolioMinimalSerializer(read_only=True, required=False)

    class Meta:
        model = Receivable
        fields = (
            'datetime',
            'type',
            'security',
            'amount',
            'is_checked_out',
            'id',
            'checkout_datetime',
            'portfolio',
            'amount_per_share',
            'share_count',
        )
        read_only_fields = [
            'type',
            'security',
            'amount',
            'is_checked_out',
            'id',
            'checkout_datetime',
            'portfolio',
            'datetime',
        ]

    def get_is_checked_out(self, obj) -> bool:
        return obj.checkout_action is not None

    def get_checkout_datetime(self, obj) -> str:
        return obj.checkout_action.datetime if obj.checkout_action is not None else None

    def save(self, **kwargs):
        instance = super().save(**kwargs)
        self._checkout_receivable(self.instance)
        return instance

    def update(self, instance, validated_data):
        return instance

    def validate(self, attrs):
        if self.instance.checkout_action is not None:
            raise AlreadyCheckedOutError
        return attrs

    def _checkout_receivable(self, receivable):
        with transaction.atomic():
            checkout = CheckoutAndDeposit.objects.create_manual(
                amount=receivable.amount,
                security=receivable.security,
                portfolio=receivable.portfolio,
                datetime=get_payday_of_receivable(receivable),
            )
            receivable.checkout_action = checkout
            receivable.save(update_fields=['checkout_action'])


class CheckoutReceivableAndWithdrawSerializer(
    serializers.ModelSerializer, ReceivableShareCountAndAmountPerShareMixin
):
    is_checked_out = serializers.SerializerMethodField()
    security = SecurityMinimalSerializer(read_only=True)
    redemption_nav_per_unit = serializers.FloatField(write_only=True)
    checkout_datetime = serializers.SerializerMethodField()
    portfolio = PortfolioMinimalSerializer(read_only=True, required=False)

    class Meta:
        model = Receivable
        fields = (
            'datetime',
            'type',
            'security',
            'amount',
            'redemption_nav_per_unit',
            'is_checked_out',
            'id',
            'checkout_datetime',
            'portfolio',
            'amount_per_share',
            'share_count',
        )
        read_only_fields = [
            'type',
            'security',
            'amount',
            'is_checked_out',
            'id',
            'checkout_datetime',
            'portfolio',
            'datetime',
        ]

    def get_is_checked_out(self, obj) -> bool:
        return obj.checkout_action is not None

    def get_checkout_datetime(self, obj) -> str:
        return obj.checkout_action.datetime if obj.checkout_action is not None else None

    def save(self, **kwargs):
        instance = super().save(**kwargs)
        self._checkout_receivable(self.instance)
        return instance

    def update(self, instance, validated_data):
        return instance

    def validate(self, attrs):
        if self.instance.checkout_action is not None:
            raise AlreadyCheckedOutError
        return attrs

    def _checkout_receivable(self, receivable):
        with transaction.atomic():
            checkout = CheckoutAndWithdrawal.objects.create_manual(
                amount=receivable.amount,
                security=receivable.security,
                redemption_nav_per_unit=self.validated_data['redemption_nav_per_unit'],
                portfolio=receivable.portfolio,
                datetime=get_payday_of_receivable(receivable),
            )
            receivable.checkout_action = checkout
            receivable.save(update_fields=['checkout_action'])

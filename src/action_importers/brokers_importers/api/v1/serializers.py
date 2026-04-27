from rest_framework import serializers
from action_importers.brokers_importers.models import BrokerTradeImportRequest
from action_importers.ddn.models import ImportStatusChoices
from portfolios.serializers_utils import CurrentPortfolioDefault
from action_importers.error_parsing import _get_parsed_errors, RowErrorDict


class BrokerTradeImportRequestSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    status = serializers.ChoiceField(
        read_only=True, choices=ImportStatusChoices.choices
    )
    id = serializers.UUIDField(source='uuid', read_only=True)
    apply_dps = serializers.BooleanField(default=False)
    apply_capital_raise = serializers.BooleanField(default=False)

    class Meta:
        model = BrokerTradeImportRequest
        fields = (
            'created',
            'status',
            'id',
            'import_file',
            'portfolio',
            'apply_dps',
            'apply_capital_raise',
            'broker',
        )
        read_only_fields = ('created', 'status', 'id')


class BrokerTradeImportRequestWithErrorsSerializer(BrokerTradeImportRequestSerializer):
    errors = serializers.SerializerMethodField()

    class Meta(BrokerTradeImportRequestSerializer.Meta):
        fields = BrokerTradeImportRequestSerializer.Meta.fields + ('errors',)
        read_only_fields = BrokerTradeImportRequestSerializer.Meta.read_only_fields + (
            'errors',
        )

    def get_errors(self, obj: BrokerTradeImportRequest) -> list[RowErrorDict]:
        return _get_parsed_errors(obj.error_message or '')

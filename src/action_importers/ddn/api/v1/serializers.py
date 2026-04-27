from rest_framework import serializers
from rest_framework.fields import BooleanField

from action_importers.ddn.models import (
    DDNImportRequest,
    ImportStatusChoices,
)
from portfolios.serializers_utils import CurrentPortfolioDefault
from action_importers.error_parsing import _get_parsed_errors, RowErrorDict


class DDNImportRequestSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    status = serializers.ChoiceField(
        read_only=True, choices=ImportStatusChoices.choices
    )
    id = serializers.UUIDField(source='uuid', read_only=True)
    apply_dps = serializers.BooleanField(default=False)
    apply_capital_raise = serializers.BooleanField(default=False)
    has_warning = serializers.SerializerMethodField(default=False)

    class Meta:
        model = DDNImportRequest
        fields = (
            'created',
            'status',
            'id',
            'import_file',
            'portfolio',
            'apply_dps',
            'apply_capital_raise',
            'has_warning',
        )
        read_only_fields = ('created', 'status', 'id', 'has_warning')

    def get_has_warning(self, obj: DDNImportRequest) -> BooleanField:
        return obj.warning_message is not None


class DDNImportRequestWithErrorsAndWarningsSerializer(DDNImportRequestSerializer):
    errors = serializers.SerializerMethodField()
    warnings = serializers.SerializerMethodField()

    class Meta(DDNImportRequestSerializer.Meta):
        fields = DDNImportRequestSerializer.Meta.fields + (
            'errors',
            'warnings',
        )
        read_only_fields = DDNImportRequestSerializer.Meta.read_only_fields + (
            'errors',
            'warnings',
        )

    def get_errors(self, obj: DDNImportRequest) -> list[RowErrorDict]:
        return _get_parsed_errors(obj.error_message or '')

    def get_warnings(self, obj: DDNImportRequest) -> list[RowErrorDict]:
        return _get_parsed_errors(obj.warning_message or '')

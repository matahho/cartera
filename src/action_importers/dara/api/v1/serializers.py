from rest_framework import serializers
from action_importers.dara.models import DaraImportRequest, ImportStatusChoices
from portfolios.serializers_utils import CurrentPortfolioDefault
from action_importers.error_parsing import _get_parsed_errors, RowErrorDict


class DaraImportRequestSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    status = serializers.ChoiceField(
        read_only=True, choices=ImportStatusChoices.choices
    )
    id = serializers.UUIDField(source='uuid', read_only=True)

    class Meta:
        model = DaraImportRequest
        fields = (
            'created',
            'status',
            'id',
            'import_file',
            'portfolio',
            'issuance_nav_per_unit',
            'apply_date',
        )
        read_only_fields = (
            'created',
            'status',
            'id',
        )


class DaraImportRequestWithErrorsSerializer(DaraImportRequestSerializer):
    errors = serializers.SerializerMethodField()

    class Meta(DaraImportRequestSerializer.Meta):
        fields = DaraImportRequestSerializer.Meta.fields + ('errors',)
        read_only_fields = DaraImportRequestSerializer.Meta.read_only_fields + (
            'errors',
        )

    def get_errors(self, obj: DaraImportRequest) -> list[RowErrorDict]:
        return _get_parsed_errors(obj.error_message or '')

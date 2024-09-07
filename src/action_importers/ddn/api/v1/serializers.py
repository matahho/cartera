from typing import List

from rest_framework import serializers

from action_importers.ddn.models import DDNImportRequest, DDNImportStatusChoices
from portfolios.serializers_utils import CurrentPortfolioDefault


class DDNImportRequestSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    status = serializers.CharField(default=DDNImportStatusChoices.PENDING)
    id = serializers.UUIDField(source='uuid', read_only=True)

    class Meta:
        model = DDNImportRequest
        fields = ('created', 'status', 'id', 'import_file', 'portfolio')
        read_only_fields = (
            'created',
            'status',
            'id',
        )


class DDNImportRequestWithErrorsSerializer(DDNImportRequestSerializer):
    errors = serializers.SerializerMethodField()

    class Meta(DDNImportRequestSerializer.Meta):
        fields = DDNImportRequestSerializer.Meta.fields + ('errors',)
        read_only_fields = DDNImportRequestSerializer.Meta.read_only_fields + (
            'errors',
        )

    def get_errors(self, obj: DDNImportRequest) -> List[str]:
        error_msg = obj.error_message or ''
        errors = error_msg.splitlines()
        return errors

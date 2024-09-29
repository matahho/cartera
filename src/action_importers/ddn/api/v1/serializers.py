import re
from typing import List, Tuple, TypedDict

from rest_framework import serializers

from action_importers.ddn.exceptions import DDNRowExceptionWrapper
from action_importers.ddn.models import DDNImportRequest, DDNImportStatusChoices
from portfolios.serializers_utils import CurrentPortfolioDefault


class RowErrorDict(TypedDict):
    row: int | None
    message: str


class DDNImportRequestSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    status = serializers.ChoiceField(
        read_only=True, choices=DDNImportStatusChoices.choices
    )
    id = serializers.UUIDField(source='uuid', read_only=True)
    apply_dps = serializers.BooleanField(default=False)
    apply_capital_raise = serializers.BooleanField(default=False)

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
        )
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

    def get_errors(self, obj: DDNImportRequest) -> List[RowErrorDict]:
        error_msg = obj.error_message or ''
        error_strs = error_msg.splitlines()
        errors = []
        for error in error_strs:
            if self._is_row_error(error):
                row, message = self._parse_row_error(error)
                errors.append(RowErrorDict(row=row, message=message))
            else:
                errors.append(RowErrorDict(row=None, message=error))
        return errors

    def _is_row_error(self, error):
        return error.startswith(str(DDNRowExceptionWrapper.MESSAGE_PREFIX))

    def _parse_row_error(self, row_error) -> Tuple[int | None, str]:
        try:
            row_str, message = row_error.split(':')
        except ValueError:
            return None, row_error.strip()
        try:
            row = re.findall(r'\d+', row_str)[0]
            return row, message.strip()

        except IndexError:
            return None, row_error.strip()

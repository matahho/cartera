from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import BaseAction
from actions.exporters.action_excel_exporter import ActionExcelExporter
from django.db.models import Sum, FloatField
from django.db.models.functions import Coalesce
from django.db.models import Value
import pytest


class TestActionExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithSomeActionsExists_tryToExportActionsIntoExcel_excelExportedCorrectly(
        self, all_actions, single_portfolio, snapshot
    ):
        queryset = (
            BaseAction.objects.filter(portfolio=single_portfolio)
            .prefetch_related('balance_changes')
            .annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                )
            )
        ).order_by('-datetime', '-created')

        serializer = GeneralPortfolioActionSerializer(queryset, many=True)

        exporter = ActionExcelExporter(
            serialized_data=serializer.data, title='Some Title'
        )
        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyActions_tryToExportActionsIntoExcel_emptyExcelEportedCorrectly(
        self, single_portfolio, snapshot
    ):
        queryset = (
            BaseAction.objects.filter(portfolio=single_portfolio)
            .prefetch_related('balance_changes')
            .annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                )
            )
        ).order_by('-datetime', '-created')

        serializer = GeneralPortfolioActionSerializer(queryset, many=True)

        exporter = ActionExcelExporter(
            serialized_data=serializer.data, title='Some Title'
        )
        formatted_data = exporter.get_formatted_data()
        assert formatted_data == []

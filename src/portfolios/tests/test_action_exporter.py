from actions.models import BaseAction
from portfolios.exporters.action_exporter import ActionExcelExporter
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
        exporter = ActionExcelExporter(
            queryset=queryset,
        )
        exporter.generate_excel()
        data = exporter.get_data()
        cleaned_data = []
        for item in data:
            for key, value in item.items():
                if key != 'id' and key != 'details':
                    cleaned_data.append({key: value})

        snapshot.assert_match(cleaned_data)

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
        )
        exporter = ActionExcelExporter(
            queryset=queryset,
        )
        exporter.generate_excel()
        data = exporter.get_data()
        for i, item in enumerate(data):
            item.pop('id')
        snapshot.assert_match(list(data))

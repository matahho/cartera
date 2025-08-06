from actions.action_pdf_exporter import ActionPDFExporter
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import BaseAction
from django.db.models import Sum, FloatField
from django.db.models.functions import Coalesce
from django.db.models import Value
import pytest


class TestActionPDFExporter:
    @pytest.mark.django_db()
    def test_portfolioWithSomeActionsExists_tryToExportActionsIntoPDF_pdfExportedCorrectly(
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
        exporter = ActionPDFExporter(serialized_data=serializer.data)

        exporter.generate_pdf()
        data = exporter._data

        cleaned_data = []
        for item in data:
            for key, value in item.items():
                if key != 'id' and key != 'details':
                    cleaned_data.append({key: value})

        snapshot.assert_match(cleaned_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyActions_tryToExportActionsIntoPDF_emptyPDFEportedCorrectly(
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
        exporter = ActionPDFExporter(serialized_data=serializer.data)

        exporter.generate_pdf()
        data = exporter._data
        for i, item in enumerate(data):
            item.pop('id')
        snapshot.assert_match(list(data))

    @pytest.mark.django_db()
    def test_portfolioWithSomeActionsExists_tryToExportActionsIntoPDF_tableTitleIsCorrectOnPDF(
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
        exporter = ActionPDFExporter(serialized_data=serializer.data)

        exporter.generate_pdf()

        exporter.get_context()[
            'title_table'
        ] = 'Action-Export-from-(1401-10-11)-to-(1402-07-19)'

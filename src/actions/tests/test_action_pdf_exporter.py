from actions.exporters.action_pdf_exporter import ActionPDFExporter
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import BaseAction
from django.db.models import Sum, FloatField
from django.db.models.functions import Coalesce
from django.db.models import Value
import pytest

from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
import datetime


@pytest.mark.skip()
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
        exporter = ActionPDFExporter(serialized_data=serializer.data, title='')

        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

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

        exporter = ActionPDFExporter(serialized_data=serializer.data, title='')
        formatted_data = exporter.get_formatted_data()
        assert formatted_data == []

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

        class TestExportView(PortfolioExporterViewMixin):
            report_base_name = 'Action Report'

            def get_report_metadata(self):
                return {
                    'portfolio_name': single_portfolio.name,
                    'to_date': datetime.date(2023, 10, 11),
                }

        view_instance = TestExportView()
        generated_title = view_instance.get_report_title()

        exporter = ActionPDFExporter(
            serialized_data=serializer.data, title=generated_title
        )
        assert (
            exporter.get_context()['title']
            == 'Action Report portfolio porfto to date 1402/07/19'
        )

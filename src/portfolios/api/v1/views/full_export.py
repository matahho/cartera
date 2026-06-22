import datetime
import logging
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import ViewSet
from accounts.permissions import HasCarteraAccess
from actions.api.v1.views.all_portfolio_actions_views import AllPortfolioActionsViewSet
from portfolios.api.permissions import HasPortfolioViewAccess
from portfolios.api.v1.views.portfolio_statistics import (
    PerformanceChartViewSet,
    PortfolioStatisticsViewSet,
)
from portfolios.exporters.portfolio_full_excel_exporter import (
    PortfolioFullExcelExporter,
)
from portfolios.exporters.portfolio_full_pdf_exporter import PortfolioFullPDFExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.views import PortfolioReceivablesViewSet
from securities.api.v1.views.options import PortfolioOptionsViewSet
from securities.api.v1.views.security_performance import SecurityViewSet
from datetime import date

logger = logging.getLogger('django')


class PortfolioFullExportViewSet(BasePortfolioViewMixin, ViewSet):
    target_date_kwarg = 'target_date'
    pagination_class = None

    def _get_target_date(self) -> date:
        target_date_str = self.request.query_params.get('target_date')
        if target_date_str:
            try:
                return datetime.date.fromisoformat(target_date_str)
            except (ValueError, TypeError):
                raise ValidationError({'target_date': 'Invalid date format.'})
        return timezone.now().date()

    def _get_view_with_params(self, view_class, query_params: dict):
        view = view_class()
        view.request = self.request
        view.kwargs = self.kwargs
        view.format_kwarg = self.format_kwarg
        view.pagination_class = None

        updated_params = self.request.query_params.copy()
        updated_params.update(query_params)
        view.request._request.GET = updated_params
        view.request._full_data_cache = None
        view.request._query_params_cache = updated_params

        return view

    def get_views_responses(self):
        target_date = self._get_target_date()
        exporters_dict = {
            'Statistics': {
                'view_class': PortfolioStatisticsViewSet,
                'query_params': {'target_date': target_date.isoformat()},
            },
            'Options': {
                'view_class': PortfolioOptionsViewSet,
                'query_params': {'target_date': target_date.isoformat()},
            },
            'Performance Chart': {
                'view_class': PerformanceChartViewSet,
                'query_params': {
                    'start_date': (
                        target_date - datetime.timedelta(days=30)
                    ).isoformat(),
                    'end_date': target_date.isoformat(),
                },
            },
            'Actions': {
                'view_class': AllPortfolioActionsViewSet,
                'query_params': {
                    'min_date': (target_date - datetime.timedelta(days=30)).isoformat(),
                    'max_date': target_date.isoformat(),
                    'aggregate_trades': 'true',
                },
            },
            'Receivables': {
                'view_class': PortfolioReceivablesViewSet,
                'query_params': {
                    'max_date': target_date.isoformat(),
                    'min_date': (target_date - datetime.timedelta(days=30)).isoformat(),
                    'not_checked_out': 'false',
                },
            },
            'Securities': {
                'view_class': SecurityViewSet,
                'query_params': {
                    'target_date': target_date.isoformat(),
                    'include_sold': 0,
                },
            },
        }
        for exporter_name, exporter_dict in exporters_dict.items():
            view_with_params = self._get_view_with_params(
                exporter_dict['view_class'], exporter_dict['query_params']
            )
            data = view_with_params._get_data_for_exporters(self.request)
            exporter_dict['excel_exporter'] = view_with_params.get_excel_exporter(data)
            exporter_dict['pdf_exporter'] = view_with_params.get_pdf_exporter(data)
            exporter_dict['base_name'] = view_with_params.report_base_name

        return exporters_dict

    def get_file_name(self):
        return 'Full-Export-at-{date}'.format(date=self._get_target_date())

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def excel_export(self, request, *args, **kwargs):
        full_exporter = PortfolioFullExcelExporter(
            excel_exporters=tuple(
                (exporter_dict['base_name'], exporter_dict['excel_exporter'])
                for exporter_dict in self.get_views_responses().values()
            )
        )
        output = full_exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{self.get_file_name()}.xlsx"'
        )
        return response

    @action(
        detail=False,
        url_path='pdf-export',
        url_name='pdf-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def pdf_export(self, request, *args, **kwargs):
        full_exporter = PortfolioFullPDFExporter(
            pdf_exporters=tuple(
                exporter_dict['pdf_exporter']
                for exporter_dict in self.get_views_responses().values()
            )
        )
        output = full_exporter.generate_pdf()
        response = HttpResponse(output.read(), content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="{self.get_file_name()}.pdf"'
        )
        return response

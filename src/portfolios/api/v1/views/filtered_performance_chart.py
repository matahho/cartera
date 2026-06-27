import datetime
from functools import cached_property

from dateutil import parser
from django.utils import timezone
from django.utils.translation import gettext_noop
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.mixins import CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from accounts.permissions import HasCarteraAccess
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.permissions import HasPortfolioViewAccess
from portfolios.api.v1.serializers.filtered_performance import (
    FilterPerformanceChartRequestSerializer,
)
from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceWithAllMarketIndicesSerializer,
)
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.calculation_contexts.filtered_context import FilteredCalculationContext
from portfolios.exporters.performance_excel_exporter import PerformanceExcelExporter
from portfolios.exporters.performance_pdf_exporter import PerformancePDFExporter
from portfolios.filtered_performance_chart_calculator import (
    calculate_filtered_performance_chart,
)
from portfolios.preferences_utils import get_portfolio_preferences
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.repository import SecurityRepository
from xtra.coin_and_usd_cache_service import CoinAndUSDCacheService
from xtra.view_mixins import MarketIndexChartAPIMixin, ChartStatusChoices


class FilteredPerformanceChartViewSet(
    BasePortfolioViewMixin,
    MarketIndexChartAPIMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
    CreateModelMixin,
):
    serializer_class = PortfolioPerformanceWithAllMarketIndicesSerializer
    permission_classes = [HasCarteraAccess, HasPortfolioViewAccess]
    excel_exporter = PerformanceExcelExporter
    pdf_exporter = PerformancePDFExporter
    report_base_name = gettext_noop('Filtered Performance Chart Report')

    def _get_request_data(self):
        if not hasattr(self, '_request_data'):
            request_serializer = FilterPerformanceChartRequestSerializer(
                data=self.request.data
            )
            request_serializer.is_valid(raise_exception=True)
            self._request_data = request_serializer.validated_data
        return self._request_data

    def get_queryset(self):
        request_data = self._get_request_data()
        start_date = request_data.get(
            'start_date', self.filtered_context.portfolio_start_datetime.date()
        )

        base_line_performance, chart = calculate_filtered_performance_chart(
            portfolio=self.request.portfolio,
            filtered_context=self.filtered_context,
            start_date=start_date,
            end_date=self.filtered_context.target_datetime.date(),
        )
        self._baseline_performance = base_line_performance
        return chart

    @cached_property
    def filtered_context(self):
        request_data = self._get_request_data()
        security_enigma_ids = request_data['excluded_security_ids']
        if not security_enigma_ids:
            raise ValidationError({'excluded_security_ids': 'This field is required.'})
        end_date = request_data.get('end_date', timezone.now().date())
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(end_date)
        security_enigma_ids = [v.strip() for v in security_enigma_ids if v.strip()]
        excluded_securities = SecurityRepository().get_many_by_enigma_id(
            security_enigma_ids
        )
        return FilteredCalculationContext(
            portfolio=self.request.portfolio,
            target_datetime=target_datetime,
            excluded_securities=excluded_securities,
        )

    def _get_all_cash_flow_actions(self):
        baseline_performance = self._get_baseline_performance()
        min_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            baseline_performance.date
        )
        return [
            action
            for action in self.filtered_context.cash_flow_actions
            if action.datetime > min_datetime
        ]

    @extend_schema(
        request=FilterPerformanceChartRequestSerializer,
        responses={200: PortfolioPerformanceWithAllMarketIndicesSerializer(many=True)},
        methods=['POST'],
    )
    def create(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def _get_baseline_performance(self):
        return self._baseline_performance

    def _get_baseline_date(self):
        return self._baseline_performance.date if self._baseline_performance else None

    def get_chart_status(self, unfiltered_qs):
        return ChartStatusChoices.NONE

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        methods=['POST'],
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def excel_export(self, request, *args, **kwargs):
        return super().excel_export(request, *args, **kwargs)

    @action(
        detail=False,
        url_path='pdf-export',
        url_name='pdf-export',
        methods=['POST'],
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def pdf_export(self, request, *args, **kwargs):
        return super().pdf_export(request, *args, **kwargs)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if hasattr(self, 'qs_list') and self.qs_list:
            last_date_performance = self.qs_list[-1]
        else:
            qs = self.filter_queryset(self.get_queryset())
            last_date_performance = qs[-1] if qs else None
        baseline_performance = self._get_baseline_performance()
        performance_exists = last_date_performance is not None
        if performance_exists:
            coin_and_usd_cache_service = CoinAndUSDCacheService()
            start_date_str = self._get_start_date_str()
            end_date_str = self._get_end_date_str()
            start_date = (
                datetime.date.fromisoformat(start_date_str)
                if start_date_str
                else baseline_performance.date
            )
            end_date = (
                datetime.date.fromisoformat(end_date_str)
                if end_date_str
                else last_date_performance.date
            )

            coin_and_usd_data = coin_and_usd_cache_service.get_range(
                start_date=start_date, end_date=end_date
            )

            context.update(
                {
                    'start_twrr': (baseline_performance.twrr or 0),
                    'coin_and_usd_data': coin_and_usd_data,
                }
            )
        return context

    def _get_start_date_str(self):
        return self.request.query_params.get('start_date')

    def _get_end_date_str(self):
        return self.request.query_params.get('end_date')

    def get_report_metadata(self) -> dict:
        start_date_str = self._get_start_date_str()
        start_date = parser.isoparse(start_date_str).date() if start_date_str else None

        end_date_str = self._get_end_date_str()
        end_date = (
            parser.isoparse(end_date_str).date()
            if end_date_str
            else timezone.now().date()
        )
        meta = super().get_report_metadata()
        meta.update(
            {
                'from_date': start_date,
                'to_date': end_date,
            }
        )
        return meta

    def get_exporter_extra_kwargs(self) -> dict:
        cur_portfolio_preferences = get_portfolio_preferences(
            self.request.portfolio, timezone.now().date()
        )
        return_rate_formula = str(cur_portfolio_preferences.return_rate_formula)
        return {'return_rate_formula': return_rate_formula}

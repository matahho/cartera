import datetime
from django.conf import settings
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import RetrieveAPIView
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from portfolios.api.v1.filters.portfolio import PortfolioPerformanceChartFilter
from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceWithAllMarketIndicesSerializer,
)
from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
    PortfolioAUMSummarySerializer,
    PortfolioStatisticsForSwaggerSerializer,
)
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.exporters.performance_excel_exporter import PerformanceExcelExporter
from portfolios.exporters.performance_pdf_exporter import PerformancePDFExporter
from portfolios.exporters.statistics_excel_exporter import StatisticsExcelExporter
from portfolios.exporters.statistics_pdf_exporter import StatisticsPDFExporter
from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.preferences_utils import get_portfolio_preferences
from portfolios.view_mixins import BasePortfolioViewMixin
from xtra.view_mixins import MarketIndexChartAPIMixin
from xtra.coin_and_usd_cache_service import CoinAndUSDCacheService
from django.utils.translation import gettext_noop
from dateutil import parser
from django.utils import timezone


class PortfolioStatisticsViewSet(
    BasePortfolioViewMixin, PortfolioExporterViewMixin, GenericViewSet, ListModelMixin
):
    queryset = PortfolioStatistics.objects.none()
    serializer_class = PortfolioStatisticsSerializer
    excel_exporter = StatisticsExcelExporter
    pdf_exporter = StatisticsPDFExporter
    report_base_name = gettext_noop('Statistics Portfolio Report')
    lookup_field = 'portfolio__uuid'
    lookup_url_kwarg = 'portfolio_uuid'
    target_date_kwarg = 'target_date'

    def get_object(self):
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        date = self._extract_target_date_from_kwargs()

        assert lookup_url_kwarg in self.kwargs, (
            'Expected view %s to be called with a URL keyword argument '
            'named "%s". Fix your URL conf, or set the `.lookup_field` '
            'attribute on the view correctly.'
            % (self.__class__.__name__, lookup_url_kwarg)
        )
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio, target_date=date
        )
        analyzer.calculate_all()

        self.check_object_permissions(self.request, self.request.portfolio)

        obj = PortfolioStatistics(
            portfolio=analyzer.portfolio,
            date=date,
            units=analyzer.nav_components.units,
            total_nav=analyzer.nav_components.total_nav,
            total_nav_minus_commission=analyzer.nav_components.total_nav_minus_commission,
            aum=analyzer.nav_components.aum,
            aum_minus_commission=analyzer.nav_components.aum_minus_commission,
            value_of_stocks=analyzer.nav_components.value_of_stocks,
            value_of_derivatives=analyzer.nav_components.value_of_derivatives,
            twrr=analyzer.twrr,
            mwrr=analyzer.mwrr,
            monthly_mwrr=analyzer.monthly_mwrr,
            monthly_twrr=analyzer.monthly_twrr,
            annual_mwrr=analyzer.annual_mwrr,
            annual_twrr=analyzer.annual_twrr,
            daily_twrr=analyzer.daily_twrr,
            daily_mwrr=analyzer.daily_mwrr,
            gain=analyzer.gain,
            daily_gain=analyzer.daily_gain,
            monthly_gain=analyzer.monthly_gain,
            annual_gain=analyzer.annual_gain,
            value_of_receivables=analyzer.nav_components.value_of_receivables,
            value_of_stocks_minus_commission=analyzer.nav_components.value_of_stocks_minus_commission,
            average_capital=analyzer.average_capital,
            fiscal_year_twrr=analyzer.fiscal_year_twrr,
            fiscal_year_mwrr=analyzer.fiscal_year_mwrr,
            fiscal_year_gain=analyzer.fiscal_year_gain,
        )
        return obj

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
        ],
        responses=PortfolioStatisticsForSwaggerSerializer,
    )
    def list(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def get_serializer(self, *args, **kwargs):
        target_date = self._extract_target_date_from_kwargs()
        return super().get_serializer(target_date, *args, **kwargs)

    def _extract_target_date_from_kwargs(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return date

    def get_report_metadata(self) -> dict:
        target_date = self._extract_target_date_from_kwargs()

        meta = super().get_report_metadata()
        meta.update(
            {
                'at_date': target_date,
            }
        )
        return meta


class PortfolioAUMSummaryAPIView(BasePortfolioViewMixin, RetrieveAPIView):
    serializer_class = PortfolioAUMSummarySerializer
    lookup_field = 'portfolio__uuid'
    lookup_url_kwarg = 'portfolio_uuid'
    target_date_kwarg = 'target_date'

    def _extract_target_date_from_kwargs(self):
        date = self.request.GET.get(self.target_date_kwarg)
        if date is None:
            return timezone.now().date()
        return datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()

    def get_object(self):
        # Perform the lookup filtering.
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        date = self._extract_target_date_from_kwargs()

        assert lookup_url_kwarg in self.kwargs, (
            'Expected view %s to be called with a URL keyword argument '
            'named "%s". Fix your URL conf, or set the `.lookup_field` '
            'attribute on the view correctly.'
            % (self.__class__.__name__, lookup_url_kwarg)
        )
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio, target_date=date
        )
        analyzer.calculate_all()

        self.check_object_permissions(self.request, self.request.portfolio)

        obj = PortfolioStatistics(
            portfolio=analyzer.portfolio,
            date=date,
            aum=analyzer.nav_components.aum,
        )
        return obj

    def get_serializer_context(self):
        context = super().get_serializer_context()

        target_date = self._extract_target_date_from_kwargs()

        prev_date_portfolio_statistics_obj = (
            PortfolioStatistics.objects.filter(
                date__lt=target_date, portfolio=self.request.portfolio
            )
            .order_by('-date')
            .first()
        )

        prev_date = prev_date_portfolio_statistics_obj.date
        prev_date_aum = prev_date_portfolio_statistics_obj.aum

        coin_and_usd_cache_service = CoinAndUSDCacheService()
        target_date_coin_and_usd_data = coin_and_usd_cache_service.get(target_date)
        prev_date_coin_and_usd_data = coin_and_usd_cache_service.get(prev_date)

        context.update(
            {
                'prev_date_aum': prev_date_aum,
                'target_date_free_usd': (
                    target_date_coin_and_usd_data.free_usd
                    if target_date_coin_and_usd_data
                    else None
                ),
                'target_date_nima_usd': (
                    target_date_coin_and_usd_data.nima_usd
                    if target_date_coin_and_usd_data
                    else None
                ),
                'prev_date_free_usd': (
                    prev_date_coin_and_usd_data.free_usd
                    if prev_date_coin_and_usd_data
                    else None
                ),
                'prev_date_nima_usd': (
                    prev_date_coin_and_usd_data.nima_usd
                    if prev_date_coin_and_usd_data
                    else None
                ),
            }
        )

        return context

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date (YYYY-MM-DD)',
                required=False,
                type=str,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PerformanceChartViewSet(
    BasePortfolioViewMixin,
    MarketIndexChartAPIMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
    ListModelMixin,
):
    serializer_class = PortfolioPerformanceWithAllMarketIndicesSerializer
    queryset = PortfolioStatistics.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioPerformanceChartFilter
    excel_exporter = PerformanceExcelExporter
    pdf_exporter = PerformancePDFExporter
    report_base_name = gettext_noop('Performance Report')

    def _get_baseline_performance(self):
        if hasattr(self, '_baseline_performance'):
            return self._baseline_performance
        baseline_date = self._get_baseline_date()
        self._baseline_performance = PortfolioStatistics.objects.filter(
            portfolio=self.request.portfolio, date=baseline_date
        ).first() or PortfolioStatistics.get_dummy_object(
            self.request.portfolio, baseline_date
        )
        return self._baseline_performance

    def _get_baseline_date(self):
        if hasattr(self, '_baseline_date'):
            return self._baseline_date
        start_date_str = self._get_start_date_str()
        if start_date_str:
            start_date = datetime.datetime.strptime(
                start_date_str, settings.DATE_STR_FORMAT
            ).date()
            user_requested_baseline_date = start_date - datetime.timedelta(days=1)
            first_performance = PortfolioStatistics.objects.filter(
                portfolio=self.request.portfolio
            ).first()
            portfolio_start_date = (
                first_performance.date if first_performance else timezone.now().date()
            )
            baseline_date = max(
                [
                    user_requested_baseline_date,
                    portfolio_start_date - datetime.timedelta(days=1),
                ]
            )
        else:
            first_performance = (
                PortfolioStatistics.objects.filter(portfolio=self.request.portfolio)
                .order_by('date')
                .first()
            )
            baseline_date = (
                first_performance.date - datetime.timedelta(days=1)
                if first_performance
                else timezone.now().date() - datetime.timedelta(days=1)
            )
        self._baseline_date = baseline_date
        return self._baseline_date

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if hasattr(self, 'qs_list') and self.qs_list:
            last_date_performance = self.qs_list[-1]
        else:
            last_date_performance = self.filter_queryset(self.get_queryset()).last()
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

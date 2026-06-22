import datetime

from django.conf import settings
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import RetrieveAPIView, ListAPIView

from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from accounts.api.filters import PortfolioManagerPerformanceChartFilter
from accounts.api.v1.serializers import (
    PortfolioManagerStatisticsSerializer,
    PortfolioManagerPerformanceSerializer,
)
from accounts.models import PortfolioManagerStatistics
from xtra.view_mixins import MarketIndexChartAPIMixin, ChartStatusChoices


class PortfolioManagerStatisticsAPIView(RetrieveAPIView):
    serializer_class = PortfolioManagerStatisticsSerializer
    queryset = PortfolioManagerStatistics.objects.all()
    target_date_kwarg = 'target_date'

    def get_object(self):
        date = self._extract_target_date_from_kwargs()
        analyzer = PortfolioManagerPerformanceAnalyzer(
            self.request.user, target_date=date
        )
        analyzer.calculate_all()
        obj = PortfolioManagerStatistics(
            portfolio_manager=analyzer.portfolio_manager,
            date=date,
            twrr=analyzer.twrr,
            monthly_twrr=analyzer.monthly_twrr,
            annual_twrr=analyzer.annual_twrr,
            daily_twrr=analyzer.daily_twrr,
            gain=analyzer.gain,
            daily_gain=analyzer.daily_gain,
            monthly_gain=analyzer.monthly_gain,
            annual_gain=analyzer.annual_gain,
            total_nav=analyzer.nav_components.total_nav,
            total_nav_minus_commission=analyzer.nav_components.total_nav_minus_commission,
            aum=analyzer.nav_components.aum,
            aum_minus_commission=analyzer.nav_components.aum_minus_commission,
            balance=analyzer.nav_components.balance,
            value_of_stocks=analyzer.nav_components.value_of_stocks,
            value_of_derivatives=analyzer.nav_components.value_of_derivatives,
            value_of_receivables=analyzer.nav_components.value_of_receivables,
            value_of_stocks_minus_commission=analyzer.nav_components.value_of_stocks_minus_commission,
        )

        return obj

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


class PortfolioManagerPerformanceChartListAPIView(
    MarketIndexChartAPIMixin, ListAPIView
):
    queryset = PortfolioManagerStatistics.objects.all()
    serializer_class = PortfolioManagerPerformanceSerializer
    start_date_kwarg = 'start_date'
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioManagerPerformanceChartFilter

    def _get_baseline_performance(self):
        if hasattr(self, '_baseline_performance'):
            return self._baseline_performance
        baseline_date = self._get_baseline_date()
        self._get_baseline_performance = PortfolioManagerStatistics.objects.filter(
            portfolio_manager=self.request.user, date=baseline_date
        ).first() or PortfolioManagerStatistics.get_dummy_object(
            self.request.user, baseline_date
        )
        return self._get_baseline_performance

    def get_chart_status(self, unfiltered_qs):
        return ChartStatusChoices.NONE

    def _get_baseline_date(self):
        if hasattr(self, '_baseline_date'):
            return self._baseline_date
        start_date_str = self._get_start_date_str()
        if start_date_str:
            start_date = datetime.datetime.strptime(
                start_date_str, settings.DATE_STR_FORMAT
            ).date()
            user_requested_baseline_date = start_date - datetime.timedelta(days=1)
            first_performance = PortfolioManagerStatistics.objects.filter(
                portfolio_manager=self.request.user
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
                PortfolioManagerStatistics.objects.filter(
                    portfolio_manager=self.request.user
                )
                .order_by('date')
                .first()
            )
            baseline_date = (
                first_performance.date - datetime.timedelta(days=1)
                if first_performance
                else timezone.now().date() - datetime.timedelta(days=1)
            )
        return baseline_date

    def _get_start_date_str(self):
        return self.request.query_params.get('start_date')

    def get_serializer_context(self):
        context = super().get_serializer_context()
        baseline_performance = self._get_baseline_performance()
        if hasattr(self, 'qs_list') and self.qs_list:
            start_date_performance = self.qs_list[0]
        else:
            start_date_performance = self.filter_queryset(self.get_queryset()).first()
        performance_exists = start_date_performance is not None
        if performance_exists:
            context.update(
                {
                    'start_twrr': (baseline_performance.twrr or 0),
                }
            )
        return context

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio_manager=self.request.user)

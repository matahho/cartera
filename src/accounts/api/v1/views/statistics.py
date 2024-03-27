import datetime

from django.conf import settings
from django.utils import timezone
from rest_framework.generics import RetrieveAPIView, ListAPIView

from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from accounts.api.v1.serializers import (
    PortfolioManagerStatisticsSerializer,
    PortfolioManagerPerformanceSerializer,
)
from accounts.models import PortfolioManagerStatistics


class PortfolioManagerStatisticsAPIView(RetrieveAPIView):
    serializer_class = PortfolioManagerStatisticsSerializer
    queryset = PortfolioManagerStatistics.objects.all()
    target_date_kwarg = 'target_date'

    def get_object(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        analyzer = PortfolioManagerPerformanceAnalyzer(
            self.request.user, target_date=date
        )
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
            total_nav=analyzer.nav_calculator.total_nav,
            aum=analyzer.nav_calculator.aum,
            balance=analyzer.nav_calculator.balance,
            value_of_securities=analyzer.nav_calculator.value_of_securities,
            value_of_receivables=analyzer.nav_calculator.value_of_receivables,
        )

        return obj


class PortfolioManagerPerformanceChartListAPIView(ListAPIView):
    queryset = PortfolioManagerStatistics.objects.all()
    serializer_class = PortfolioManagerPerformanceSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio_manager=self.request.user)

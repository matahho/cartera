from django.utils import timezone
from rest_framework.generics import ListAPIView, RetrieveAPIView

from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin


class PortfolioStatisticsAPIView(BasePortfolioViewMixin, RetrieveAPIView):
    serializer_class = PortfolioStatisticsSerializer
    lookup_field = 'portfolio__uuid'
    lookup_url_kwarg = 'portfolio_uuid'
    queryset = PortfolioStatistics.objects.all()

    def get_object(self):
        # Perform the lookup filtering.
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field

        assert lookup_url_kwarg in self.kwargs, (
            'Expected view %s to be called with a URL keyword argument '
            'named "%s". Fix your URL conf, or set the `.lookup_field` '
            'attribute on the view correctly.'
            % (self.__class__.__name__, lookup_url_kwarg)
        )
        analyzer = PortfolioPerformanceAnalyzer(self.request.portfolio)

        self.check_object_permissions(self.request, self.request.portfolio)

        obj = PortfolioStatistics(
            portfolio=analyzer.portfolio,
            date=timezone.now().date(),
            units=analyzer.nav_calculator.units,
            total_nav=analyzer.nav_calculator.total_nav,
            nav_per_unit=analyzer.nav_calculator.nav_per_unit,
            aum=analyzer.nav_calculator.aum,
            value_of_securities=analyzer.nav_calculator.value_of_securities,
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
            value_of_receivables=analyzer.nav_calculator.value_of_receivables,
        )
        return obj


class PerformanceChartListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = PortfolioPerformanceSerializer
    queryset = PortfolioStatistics.objects.all()

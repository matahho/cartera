from django.utils import timezone
from rest_framework.generics import RetrieveAPIView

from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from accounts.api.v1.serializers.statistics import PortfolioManagerStatisticsSerializer
from accounts.models import PortfolioManagerStatistics


class PortfolioManagerStatisticsAPIView(RetrieveAPIView):
    serializer_class = PortfolioManagerStatisticsSerializer
    queryset = PortfolioManagerStatistics.objects.all()

    def get_object(self):
        analyzer = PortfolioManagerPerformanceAnalyzer(self.request.user)
        obj = PortfolioManagerStatistics(
            portfolio_manager=analyzer.portfolio_manager,
            date=timezone.now().date(),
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
        )

        return obj

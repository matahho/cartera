from rest_framework.generics import ListAPIView
from silk.profiling.profiler import silk_profile

from portfolios.tasks import recalculate_portfolio_statistics_from_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security
from securities.security_aggregation import SecurityAggregation


class OwnedSecuritiesListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = SecurityMinimalSerializer
    queryset = Security.objects.all()

    def get_queryset(self):
        return SecurityAggregation.get_all_time_owned_securities_of_a_portfolio(
            self.request.portfolio
        )


class TempRecalculateChart(BasePortfolioViewMixin, ListAPIView):
    serializer_class = SecurityMinimalSerializer

    def get_queryset(self):
        with silk_profile(name='recalculate'):
            recalculate_portfolio_statistics_from_a_date(
                self.request.portfolio.id, '2026-06-15'
            )
            return Security.objects.none()

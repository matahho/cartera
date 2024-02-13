from rest_framework.generics import ListAPIView, RetrieveAPIView

from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from portfolios.models import PortfolioStatistics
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
        obj = (
            PortfolioStatistics.objects.filter(portfolio=self.request.portfolio)
            .order_by('-date')
            .first()
        )

        self.check_object_permissions(self.request, obj)

        return obj


class PerformanceChartListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = PortfolioPerformanceSerializer
    queryset = PortfolioStatistics.objects.all()

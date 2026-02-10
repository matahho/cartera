from django_filters import rest_framework as filters

from accounts.models import PortfolioManagerStatistics
from actions.api.filters.all_actions import AllActionsFilter


class PortfolioManagerAllActionsFilter(AllActionsFilter):
    def _get_default_filter(self):
        return {'portfolio__portfolio_manager': self.request.user}


class PortfolioManagerPerformanceChartFilter(filters.FilterSet):
    end_date = filters.DateFilter(field_name='date', lookup_expr='lte')
    start_date = filters.DateFilter(field_name='date', lookup_expr='gte')

    class Meta:
        model = PortfolioManagerStatistics
        fields = ('start_date', 'end_date')

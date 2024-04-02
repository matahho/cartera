from django_filters import rest_framework as filters

from portfolios.models import Portfolio, PortfolioStatistics
from portfolios.models.portfolio import PortfolioStatusChoice


class PortfolioFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(
        field_name='status', distinct=False, choices=PortfolioStatusChoice.choices
    )

    class Meta:
        model = Portfolio
        fields = ('status',)


class PortfolioPerformanceChartFilter(filters.FilterSet):
    end_date = filters.DateFilter(field_name='date', lookup_expr='lte')
    start_date = filters.DateFilter(field_name='date', lookup_expr='gte')

    class Meta:
        model = PortfolioStatistics
        fields = ('start_date', 'end_date')

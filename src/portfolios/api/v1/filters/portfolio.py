from django_filters import rest_framework as filters

from portfolios.models import Portfolio
from portfolios.models.portfolio import PortfolioStatusChoice


class PortfolioFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(
        field_name='status', distinct=False, choices=PortfolioStatusChoice.choices
    )

    class Meta:
        model = Portfolio
        fields = ('status',)

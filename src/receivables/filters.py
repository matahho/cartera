from django_filters import rest_framework as filters

from receivables.models import Receivable


class ReceivablesFilter(filters.FilterSet):
    not_checked_out = filters.BooleanFilter(
        field_name='checkout_action', lookup_expr='isnull'
    )
    max_date = filters.DateFilter(field_name='datetime', lookup_expr='date__lte')
    min_date = filters.DateFilter(field_name='datetime', lookup_expr='date__gte')

    class Meta:
        model = Receivable
        fields = ('max_date', 'not_checked_out', 'min_date')

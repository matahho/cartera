from django_filters import rest_framework as filters
from brokers.models import Broker


class BrokerFilter(filters.FilterSet):
    has_oms = filters.BooleanFilter(method='filter_has_oms')

    def filter_has_oms(self, queryset, name, value):
        if value:
            return queryset.exclude(oms__isnull=True)
        return queryset

    class Meta:
        model = Broker
        fields = ['has_oms']

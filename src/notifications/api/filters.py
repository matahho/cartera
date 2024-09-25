import django_filters as filters

from notifications.models import PortfolioNotification


class NotificationFilterSet(filters.FilterSet):
    end_date = filters.DateFilter(field_name='created', lookup_expr='date__lte')
    start_date = filters.DateFilter(field_name='created', lookup_expr='date__gte')
    portfolio_id = filters.UUIDFilter(field_name='portfolio', lookup_expr='uuid')
    unread_only = filters.BooleanFilter(method='filter_by_unread')

    class Meta:
        model = PortfolioNotification
        fields = (
            'start_date',
            'end_date',
            'portfolio_id',
            'unread_only',
        )

    def filter_by_unread(self, qs, field_name, unread_only):
        if unread_only:
            return qs.filter(read_at__isnull=True)
        return qs

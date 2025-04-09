import datetime
import zoneinfo

from django.db.models import Q
from django.utils import timezone
from django_filters import rest_framework as filters

from receivables.models import Receivable
from securities.models.security import SecurityTypeChoices


class ReceivablesFilter(filters.FilterSet):
    not_checked_out = filters.BooleanFilter(method='filter_by_not_checked_out')
    max_date = filters.DateFilter(method='filter_by_max_date')
    min_date = filters.DateFilter(method='filter_by_min_date')
    security_id = filters.CharFilter(field_name='security', lookup_expr='enigma_id')
    security_type = filters.MultipleChoiceFilter(
        field_name='security',
        method='filter_by_security_type',
        choices=SecurityTypeChoices.choices,
    )

    class Meta:
        model = Receivable
        fields = ('max_date', 'not_checked_out', 'min_date')

    def filter_by_max_date(self, qs, field_name, max_date):
        max_date = datetime.datetime.combine(max_date, datetime.time(0, 0, 0))
        max_date = max_date + datetime.timedelta(days=1)
        max_datetime = timezone.make_aware(
            max_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
        )
        return qs.filter(datetime__lt=max_datetime)

    def filter_by_min_date(self, qs, field_name, min_date):
        min_date = datetime.datetime.combine(min_date, datetime.time(0, 0, 0))
        min_datetime = timezone.make_aware(
            min_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
        )
        return qs.filter(datetime__gte=min_datetime)

    def filter_by_not_checked_out(self, qs, field_name, not_checked_out):
        if not_checked_out:
            return qs.filter(
                checkout_and_deposit__isnull=True, checkout_and_withdrawal__isnull=True
            )
        else:
            return qs.filter(
                Q(checkout_and_deposit__isnull=False)
                | Q(checkout_and_withdrawal__isnull=False)
            )

    def filter_by_security_type(self, qs, field_name, security_type_list):
        return qs.filter(security__security_type__in=security_type_list)

from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import get_object_or_404
from rest_framework.viewsets import ReadOnlyModelViewSet

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer import SecurityAnalyzer
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import (
    SecurityAggregation,
    SecurityChange,
    SecurityPerformance,
)
from securities.utils import get_security_performance_for_a_datetime


class SecurityViewSet(BasePortfolioViewMixin, ReadOnlyModelViewSet):
    serializer_class = SecuritySerializer
    queryset = SecurityAggregation.objects.all().select_related(
        'security_performance',
        'security',
    )
    lookup_field = 'security__enigma_id'
    target_date_kwarg = 'target_date'

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
        ],
    )
    def list(self, *args, **kwargs):
        return super().list(*args, **kwargs)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
        ],
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, **kwargs)

    def get_queryset(self):
        if self.target_date_kwarg in self.request.GET:
            return self.get_queryset_for_a_date(
                get_timezone_adjusted_max_datetime_of_a_date(
                    self.request.GET[self.target_date_kwarg]
                )
            )
        return self.get_queryset_for_a_date(timezone.now())

    def get_object(self):
        if self.target_date_kwarg in self.request.GET:
            return self.get_object_for_a_date(
                get_timezone_adjusted_max_datetime_of_a_date(
                    self.request.GET[self.target_date_kwarg]
                )
            )
        return self.get_object_for_a_date(timezone.now())

    def get_queryset_for_a_date(self, target_datetime):
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime, portfolio=self.request.portfolio
        ).distinct('security')
        owned_securities = [change.security for change in security_changes]

        aggregations = [
            SecurityAggregation(
                portfolio=self.request.portfolio,
                security=security,
                total_tradable_volume=SecurityAggregation.get_total_tradable_shares_count_for_a_date(
                    security, target_datetime, self.request.portfolio
                ),
                total_non_tradable_volume=SecurityAggregation.get_total_non_tradable_shares_count_for_a_date(
                    security, target_datetime, self.request.portfolio
                ),
            )
            for security in owned_securities
        ]
        for item in aggregations:
            analyzer = SecurityAnalyzer(
                target_datetime=target_datetime,
                security=item.security,
                portfolio=item.portfolio,
            )
            analyzer.calculate_all()
            performance = SecurityPerformance(
                cost=analyzer.cost,
                sold_value=analyzer.sold_value,
                sold_volume=analyzer.sold_volume,
                security_aggregation=item,
                datetime=target_datetime,
            )
            item.security_performance = performance
        return aggregations

    def get_object_for_a_date(self, target_datetime):
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        filter_kwargs = {self.lookup_field: self.kwargs[lookup_url_kwarg]}
        security_aggregation = get_object_or_404(SecurityAggregation, **filter_kwargs)
        security_performance = get_security_performance_for_a_datetime(
            portfolio=self.request.portfolio,
            security=security_aggregation.security,
            datetime=target_datetime,
        )
        aggregation_for_a_date = security_performance.security_aggregation
        aggregation_for_a_date.security_performance = security_performance
        return aggregation_for_a_date

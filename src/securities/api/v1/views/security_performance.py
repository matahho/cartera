from datetime import datetime

from django.conf import settings
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities import price
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import (
    SecurityAggregation,
    SecurityChange,
)
from securities.performance_utils import get_security_performance_for_a_datetime


class SecurityViewSet(BasePortfolioViewMixin, GenericViewSet, ListModelMixin):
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
    def list(self, request, *args, **kwargs):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()

        return self.list_for_a_date(request, date, *args, **kwargs)

    def list_for_a_date(self, request, date, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], date
            )
            item['yesterday_price'] = price.get_yesterday_price_of_security_for_a_date(
                item['id'], date
            )
        return Response(response_data)

    def get_queryset(self):
        if self.target_date_kwarg in self.request.GET:
            return self.get_queryset_for_a_date(
                get_timezone_adjusted_max_datetime_of_a_date(
                    self.request.GET[self.target_date_kwarg]
                )
            )
        return SecurityAggregation.objects.filter(portfolio=self.request.portfolio)

    def get_queryset_for_a_date(self, target_datetime):
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime, portfolio=self.request.portfolio
        ).distinct('security')
        owned_securities = [change.security for change in security_changes]

        security_performances = [
            get_security_performance_for_a_datetime(
                self.request.portfolio, security, target_datetime
            )
            for security in owned_securities
        ]

        aggregations = [
            security_performance.security_aggregation
            for security_performance in security_performances
        ]

        return aggregations

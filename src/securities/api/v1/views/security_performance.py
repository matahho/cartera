from datetime import timedelta, datetime
from django.conf import settings

from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import (
    SecurityAggregation,
    SecurityChange,
)
from securities import price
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
    def list(self, request, *args, **kwargs):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()

        return self.list_for_a_date(request, date, *args, **kwargs)

    def list_for_a_date(self, request, date, *args, **kwargs):
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], target_datetime.date()
            )
            item['yesterday_price'] = price.get_price_of_security_for_a_date(
                item['id'], date - timedelta(days=1)
            )
        return Response(response_data)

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
    def retrieve(self, request, *args, **kwargs):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()

        return self.retrieve_for_a_date(request, date, *args, **kwargs)

    def retrieve_for_a_date(self, request, date, *args, **kwargs):
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        response_data = serializer.data
        response_data['close_price'] = price.get_price_of_security_for_a_date(
            response_data['id'], target_datetime.date()
        )
        response_data['yesterday_price'] = price.get_price_of_security_for_a_date(
            response_data['id'], date - timedelta(days=1)
        )
        return Response(response_data)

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
        return aggregation_for_a_date

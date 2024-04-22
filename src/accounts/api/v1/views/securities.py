from datetime import timedelta

from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.api.v1.serializers.security import (
    SecurityForPortfolioManagerPerformanceSerializer,
)
from securities.models import SecurityAggregation, SecurityChange
from securities import price


class PortfolioManagerSecurityAPIView(GenericAPIView):
    serializer_class = SecurityForPortfolioManagerPerformanceSerializer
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
    def get(self, request, *args, **kwargs):
        if self.target_date_kwarg in self.request.GET:
            return self.get_for_a_date(request, *args, **kwargs)
        owned_security_aggregations = (
            SecurityAggregation.objects.filter(
                portfolio__portfolio_manager=self.request.user,
            )
            .distinct('security')
            .only('security')
        )

        serializer = self.get_serializer(
            [
                PortfolioManagerSecurityAdapter(
                    self.request.user,
                    aggregation.security,
                )
                for aggregation in owned_security_aggregations
            ],
            many=True,
        )

        return Response(serializer.data)

    def get_for_a_date(self, request, *args, **kwargs):
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.request.GET[self.target_date_kwarg]
        )
        security_changes = (
            SecurityChange.objects.filter(
                datetime__lte=target_datetime,
                portfolio__portfolio_manager=self.request.user,
            )
            .distinct('security')
            .only('security')
        )
        serializer = self.get_serializer(
            [
                PortfolioManagerSecurityAdapter(
                    self.request.user, change.security, target_datetime=target_datetime
                )
                for change in security_changes
            ],
            many=True,
        )
        response_data = serializer.data

        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], target_datetime.date()
            )
            item['yesterday_price'] = price.get_price_of_security_for_a_date(
                item['id'], (target_datetime - timedelta(days=1)).date()
            )

        return Response(response_data)

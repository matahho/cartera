from datetime import datetime

from django.conf import settings
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.price_v2 import Price
from securities.api.v1.serializers.security import (
    SecurityForPortfolioManagerPerformanceSerializer,
)
from securities.models import Security
from securities.security_aggregation import SecurityAggregation


class PortfolioManagerSecurityAPIView(GenericAPIView):
    serializer_class = SecurityForPortfolioManagerPerformanceSerializer
    target_date_kwarg = 'target_date'
    include_sold_securities_kwarg = 'include_sold'

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='include_sold',
                location=OpenApiParameter.QUERY,
                description='Add sold securities',
                required=False,
                type=bool,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is not None:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return self.get_for_a_date(request, date, *args, **kwargs)

    def get_for_a_date(self, request, date: datetime.date, *args, **kwargs):
        target_datetime = timezone.now()
        if date is not None:
            target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        stocks_dict = SecurityAggregation.get_traded_stocks_for_a_datetime(
            datetime=target_datetime,
            filter_kwargs={'portfolio__portfolio_manager': self.request.user},
            include_sold=self._include_sold(),
        )

        owned_stocks_security_objs = Security.objects.filter(
            enigma_id__in=stocks_dict.keys()
        )
        serializer = self.get_serializer(
            [
                PortfolioManagerSecurityAdapter(
                    self.request.user,
                    security,
                    target_datetime=target_datetime if date else None,
                )
                for security in owned_stocks_security_objs
            ],
            many=True,
        )
        response_data = serializer.data
        price = Price()
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], date or target_datetime.date()
            )
            item['yesterday_price'] = price.get_yesterday_price_of_security_for_a_date(
                item['id'], date or target_datetime.date()
            )
        response_data = sorted(
            response_data, key=lambda x: x['performance']['value'], reverse=True
        )
        return Response(response_data)

    def _include_sold(self):
        return (
            self.include_sold_securities_kwarg in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.include_sold_securities_kwarg]
            )
        )

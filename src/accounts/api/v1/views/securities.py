from datetime import datetime

from django.conf import settings
from django.db.models import Sum
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities import price
from securities.api.v1.serializers.security import (
    SecurityForPortfolioManagerPerformanceSerializer,
)
from securities.models import SecurityChange, Security
from securities.models.security import OPTION_TYPES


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
        qs = (
            SecurityChange.objects.exclude(security__security_type__in=OPTION_TYPES)
            .filter(
                datetime__lte=target_datetime,
                portfolio__portfolio_manager=self.request.user,
            )
            .values('security')
            .order_by('security_id')
            .annotate(total=Sum('volume_change'))
        )
        if self._include_sold():
            owned_security_ids = qs.values_list('security', flat=True)
        else:
            owned_security_ids = qs.exclude(total=0).values_list('security', flat=True)
        owned_securities = Security.objects.filter(id__in=owned_security_ids)
        serializer = self.get_serializer(
            [
                PortfolioManagerSecurityAdapter(
                    self.request.user,
                    security,
                    target_datetime=target_datetime if date else None,
                )
                for security in owned_securities
            ],
            many=True,
        )
        response_data = serializer.data

        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], date or target_datetime.date()
            )
            item['yesterday_price'] = price.get_yesterday_price_of_security_for_a_date(
                item['id'], date or target_datetime.date()
            )

        return Response(response_data)

    def _include_sold(self):
        return (
            self.include_sold_securities_kwarg in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.include_sold_securities_kwarg]
            )
        )

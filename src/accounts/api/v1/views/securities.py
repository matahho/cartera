from datetime import timedelta, datetime
from django.utils import timezone
from django.conf import settings


from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.api.v1.serializers.security import (
    SecurityForPortfolioManagerPerformanceSerializer,
)
from securities.models import SecurityChange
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
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()

        return self.get_for_a_date(request, date, *args, **kwargs)

    def get_for_a_date(self, request, date: datetime.date, *args, **kwargs):
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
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
                item['id'], date - timedelta(days=1)
            )

        return Response(response_data)

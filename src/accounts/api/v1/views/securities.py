from datetime import datetime

from django.conf import settings
from django.db.models import Sum
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from actions.capital_raise.models import CapitalRaise
from actions.models import ActionTypeChoice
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
        owned_stocks = (
            SecurityChange.objects.filter(
                datetime__lte=target_datetime,
                portfolio__portfolio_manager=self.request.user,
            )
            .exclude(security__security_type__in=OPTION_TYPES)
            .exclude(action__action_type=ActionTypeChoice.CAPITAL_RAISE)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_stocks:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        capital_raises = CapitalRaise.objects.filter(
            datetime__lte=target_datetime,
            portfolio__portfolio_manager=self.request.user,
        ).select_related('security')
        for item in capital_raises:
            stocks_dict[item.security.enigma_id] = (
                stocks_dict.get(item.security.enigma_id, 0)
                + item.get_dynamic_issued_bonus_share_volume()
            )
            if item.stock_right_security:
                stocks_dict[item.stock_right_security.enigma_id] = (
                    stocks_dict.get(item.stock_right_security.enigma_id, 0)
                    + item.get_dynamic_issued_stocks_right_volume()
                )

        if not self._include_sold():
            stocks_dict = {
                k: volume for k, volume in stocks_dict.items() if volume != 0
            }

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

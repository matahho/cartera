from datetime import datetime

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters.options import PortfolioManagerOptionAdapter
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.api.v1.serializers.option_analyzer import (
    OptionForPortfolioManagerSerializer,
)
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
from securities.price_v2 import Price


class PortfolioManagerOptionsAPIView(GenericAPIView):
    serializer_class = OptionForPortfolioManagerSerializer
    target_date_kwarg = 'target_date'
    option_filter = Q(
        security__security_type__in=[
            SecurityTypeChoices.OPTION,
            SecurityTypeChoices.INSURER_OPTION,
        ]
    )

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
        if date is not None:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return self.get_for_a_date(request, date, *args, **kwargs)

    def get_for_a_date(self, request, date: datetime.date, *args, **kwargs):
        target_datetime = timezone.now()
        if date is not None:
            target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        security_changes = (
            SecurityChange.objects.filter(
                self.option_filter,
                datetime__lte=target_datetime,
                portfolio__portfolio_manager=self.request.user,
            )
            .distinct('security')
            .only('security')
            .prefetch_related('security__option_detail')
        )
        serializer = self.get_serializer(
            [
                PortfolioManagerOptionAdapter(
                    self.request.user,
                    change.security,
                    target_datetime=target_datetime if date else None,
                )
                for change in security_changes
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
        response_data = sorted(response_data, key=lambda x: x['value'], reverse=True)
        return Response(response_data)

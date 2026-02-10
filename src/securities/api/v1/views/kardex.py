import datetime

from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.kardex import KardexEntrySerializer
from securities.kardex.kardex import Kardex
from securities.models import SecurityWithTradeMarket


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='start_date',
            location=OpenApiParameter.QUERY,
            description='start date',
            required=True,
            type=str,
        ),
        OpenApiParameter(
            name='end_date',
            location=OpenApiParameter.QUERY,
            description='end date',
            required=True,
            type=str,
        ),
        OpenApiParameter(
            name='security_ids',
            location=OpenApiParameter.QUERY,
            description='end date',
            required=True,
            type=str,
            many=True,
        ),
    ],
)
class KardexAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = KardexEntrySerializer

    def get_queryset(self):
        security_enigma_ids = self.request.query_params.getlist('security_ids')
        if not security_enigma_ids:
            raise ValidationError({'security_ids': 'This field is required.'})

        security_enigma_ids = [v.strip() for v in security_enigma_ids if v.strip()]

        start_date = self.request.query_params.get('start_date')
        if not start_date:
            raise ValidationError({'start_date': 'This field is required.'})
        start_date = datetime.datetime.strptime(
            start_date, settings.DATE_STR_FORMAT
        ).date()

        end_date = self.request.query_params.get('end_date')
        if not end_date:
            raise ValidationError({'end_date': 'This field is required.'})
        end_date = datetime.datetime.strptime(end_date, settings.DATE_STR_FORMAT).date()

        securities = SecurityWithTradeMarket.objects.filter(
            enigma_id__in=security_enigma_ids
        )
        kardex = Kardex(
            portfolio=self.request.portfolio,
            start_date=start_date,
            end_date=end_date,
            security_with_trade_market_list=securities,
        )
        return kardex.calculate_and_get_kardexes()

    def filter_queryset(self, queryset):
        return queryset

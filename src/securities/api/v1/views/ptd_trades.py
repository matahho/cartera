from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.ptd_trades import (
    PTDTradeEntrySerializer,
    PTDTradeFilterSerializer,
)
from securities.reports.ptd_trades.ptd_trades import PTDTrades
from securities.repository import SecurityRepository


@extend_schema(
    request=PTDTradeFilterSerializer,
    responses={200: PTDTradeEntrySerializer(many=True)},
    methods=['POST'],
)
class PTDTradesAPIView(BasePortfolioViewMixin, CreateAPIView):
    serializer_class = PTDTradeFilterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            securities = SecurityRepository().get_many_by_enigma_id(
                serializer.validated_data['security_ids']
            )
        except KeyError as e:
            raise NotFound(_(f'Not Found Security with id: {e.args[0]} '))
        ptd_trades = PTDTrades(
            portfolio=request.portfolio,
            security_with_trade_market_list=securities,
            start_date=serializer.validated_data['start_date'],
            end_date=serializer.validated_data['end_date'],
            aggregate_by=serializer.validated_data['aggregate_by'],
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        return Response(data)

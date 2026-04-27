from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.kardex import (
    KardexEntrySerializer,
    KardexRequestSerializer,
)
from securities.reports.kardex.kardex import Kardex
from securities.repository import SecurityRepository


@extend_schema(
    request=KardexRequestSerializer,
    responses={200: KardexEntrySerializer(many=True)},
    methods=['POST'],
)
class KardexAPIView(BasePortfolioViewMixin, GenericAPIView):
    serializer_class = KardexEntrySerializer

    def post(self, request, *args, **kwargs):
        request_serializer = KardexRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)

        security_enigma_ids = request_serializer.validated_data['security_ids']
        if not security_enigma_ids:
            raise ValidationError({'security_ids': 'This field is required.'})

        security_enigma_ids = [v.strip() for v in security_enigma_ids if v.strip()]

        start_date = request_serializer.validated_data['start_date']
        end_date = request_serializer.validated_data['end_date']

        securities = SecurityRepository().get_many_by_enigma_id(security_enigma_ids)
        kardex = Kardex(
            portfolio=request.portfolio,
            start_date=start_date,
            end_date=end_date,
            security_with_trade_market_list=securities,
        )
        queryset = kardex.calculate_and_get_kardexes()

        response_serializer = self.get_serializer(queryset, many=True)
        return Response(response_serializer.data)

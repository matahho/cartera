from django.utils.translation import gettext_lazy as _, gettext_noop
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.mixins import CreateModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import HasPortfolioViewAccess
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.ptd_trades import (
    PTDTradeEntrySerializer,
    PTDTradeFilterSerializer,
)
from securities.exporters.ptd_trades_excel_exporter import PTDTradesExcelExporter
from securities.exporters.ptd_trades_pdf_exporter import PTDTradesPDFExporter
from securities.reports.ptd_trades.ptd_trades import PTDTrades
from securities.repository import SecurityRepository


class PTDTradesViewSet(
    BasePortfolioViewMixin, PortfolioExporterViewMixin, CreateModelMixin, GenericViewSet
):
    permission_classes = [HasCarteraAccess, HasPortfolioViewAccess]
    serializer_class = PTDTradeFilterSerializer
    pdf_exporter = PTDTradesPDFExporter
    excel_exporter = PTDTradesExcelExporter
    report_base_name = gettext_noop('PTD Trades Report')
    data_fetch_method = 'create'

    @extend_schema(
        request=PTDTradeFilterSerializer,
        responses={200: PTDTradeEntrySerializer(many=True)},
    )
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

    def get_report_metadata(self) -> dict:
        metadata = super().get_report_metadata()
        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        metadata.update(
            {
                'from_date': serializer.validated_data['start_date'],
                'to_date': serializer.validated_data['end_date'],
            }
        )
        return metadata

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        methods=['POST'],
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def excel_export(self, request, *args, **kwargs):
        return super().excel_export(request, *args, **kwargs)

    @action(
        detail=False,
        url_path='pdf-export',
        url_name='pdf-export',
        methods=['POST'],
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def pdf_export(self, request, *args, **kwargs):
        return super().pdf_export(request, *args, **kwargs)

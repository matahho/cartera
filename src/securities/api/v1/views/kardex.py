from django.utils.translation import gettext_noop
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.mixins import CreateModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import HasPortfolioViewAccess
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.kardex import (
    KardexEntrySerializer,
    KardexRequestSerializer,
)
from securities.exporters.kardex_excel_exporter import KardexExcelExporter
from securities.exporters.kardex_pdf_exporter import KardexPDFExporter
from securities.reports.kardex.kardex import Kardex
from securities.repository import SecurityRepository


class KardexViewSet(
    BasePortfolioViewMixin, PortfolioExporterViewMixin, CreateModelMixin, GenericViewSet
):
    permission_classes = [HasCarteraAccess, HasPortfolioViewAccess]
    serializer_class = KardexEntrySerializer
    pdf_exporter = KardexPDFExporter
    excel_exporter = KardexExcelExporter
    report_base_name = gettext_noop('Kardex Report')
    data_fetch_method = 'create'

    def _get_request_data(self):
        if not hasattr(self, '_request_data'):
            request_serializer = KardexRequestSerializer(data=self.request.data)
            request_serializer.is_valid(raise_exception=True)
            self._request_data = request_serializer.validated_data
        return self._request_data

    @extend_schema(
        request=KardexRequestSerializer,
        responses={200: KardexEntrySerializer(many=True)},
        methods=['POST'],
    )
    def create(self, request, *args, **kwargs):
        request_data = self._get_request_data()
        security_enigma_ids = request_data['security_ids']
        if not security_enigma_ids:
            raise ValidationError({'security_ids': 'This field is required.'})

        security_enigma_ids = [v.strip() for v in security_enigma_ids if v.strip()]

        start_date = request_data['start_date']
        end_date = request_data['end_date']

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

    def get_report_metadata(self) -> dict:
        metadata = super().get_report_metadata()
        request_data = self._get_request_data()
        start_date = request_data['start_date']
        end_date = request_data['end_date']
        metadata.update(
            {
                'from_date': start_date,
                'to_date': end_date,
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

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin
from rest_framework.viewsets import ReadOnlyModelViewSet
from core.paginators import CarteraPageNumberPagination
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from receivables.exporters.receivable_excel_exporter import ReceivableExcelExporter
from receivables.exporters.receivable_pdf_exporter import ReceivablePDFExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.serializers import (
    ReceivableSerializer,
    CheckoutReceivableAndDepositSerializer,
    CheckoutReceivableAndWithdrawSerializer,
)
from receivables.api.v1.filters import ReceivablesFilter
from receivables.models import Receivable
from rest_framework import filters
from drf_spectacular.utils import extend_schema, OpenApiParameter
from django.utils.translation import gettext_noop
from dateutil import parser
from django.utils import timezone


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='ordering',
            location=OpenApiParameter.QUERY,
            description='Which field to use when ordering the results. Available fields: datetime',
            required=False,
            type=str,
        )
    ]
)
class PortfolioReceivablesViewSet(
    BasePortfolioViewMixin,
    PortfolioExporterViewMixin,
    ReadOnlyModelViewSet,
):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.select_related('security', 'portfolio').all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ReceivablesFilter
    ordering_fields = ['datetime']
    pagination_class = CarteraPageNumberPagination
    excel_exporter = ReceivableExcelExporter
    pdf_exporter = ReceivablePDFExporter
    report_base_name = gettext_noop('Receivable Report')

    def get_report_metadata(self) -> dict:
        min_date_str = self.request.query_params.get('min_date')
        min_date = parser.isoparse(min_date_str).date() if min_date_str else None

        max_date_str = self.request.query_params.get('max_date')
        max_date = (
            parser.isoparse(max_date_str).date()
            if max_date_str
            else timezone.now().date()
        )
        meta = super().get_report_metadata()
        meta.update(
            {
                'from_date': min_date,
                'to_date': max_date,
            }
        )
        return meta


class PortfolioReceivablesCheckoutAndDepositAPIView(
    BasePortfolioViewMixin, GenericAPIView, UpdateModelMixin
):
    serializer_class = CheckoutReceivableAndDepositSerializer
    queryset = Receivable.objects.all()

    def post(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class PortfolioReceivablesCheckoutAndWithdrawAPIView(
    BasePortfolioViewMixin, GenericAPIView, UpdateModelMixin
):
    serializer_class = CheckoutReceivableAndWithdrawSerializer
    queryset = Receivable.objects.all()

    def post(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

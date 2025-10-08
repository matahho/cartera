from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin
from rest_framework.viewsets import ReadOnlyModelViewSet
from core.paginators import CarteraPageNumberPagination
from core.settings.base import DATE_STR_FORMAT
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from receivables.receivable_exporter import ReceivableExcelExporter
from receivables.receivable_pdf_exporter import ReceivablePDFExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.serializers import (
    ReceivableSerializer,
    CheckoutReceivableAndDepositSerializer,
    CheckoutReceivableAndWithdrawSerializer,
)
from receivables.api.v1.filters import ReceivablesFilter
from receivables.models import Receivable
from datetime import datetime
from core.utils.jalali import jalali_date
from rest_framework import filters
from drf_spectacular.utils import extend_schema, OpenApiParameter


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
    queryset = Receivable.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ReceivablesFilter
    ordering_fields = ['datetime']
    pagination_class = CarteraPageNumberPagination

    excel_exporter = ReceivableExcelExporter
    pdf_exporter = ReceivablePDFExporter
    exported_file_name_prefix = 'Receivable-Export'

    def get_file_name(self) -> str:
        file_name = self.exported_file_name_prefix
        min_date_str = self.request.query_params.get('min_date')
        max_date_str = self.request.query_params.get('max_date')
        if min_date_str:
            min_date = jalali_date(
                datetime.strptime(min_date_str, DATE_STR_FORMAT).date()
            )
            file_name += '-from-{min_date}'.format(min_date=min_date)
        if max_date_str:
            max_date = jalali_date(
                datetime.strptime(max_date_str, DATE_STR_FORMAT).date()
            )
            file_name += '-to-{max_date}'.format(max_date=max_date)
        return file_name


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

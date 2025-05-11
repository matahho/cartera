from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin
from rest_framework.viewsets import ReadOnlyModelViewSet
from core.paginators import CarteraPageNumberPagination
from core.settings.base import DATE_STR_FORMAT
from portfolios.api.v1.views.export_mixins import PortfolioExcelExporterViewMixin
from receivables.receivable_exporter import ReceivableExcelExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.serializers import (
    ReceivableSerializer,
    CheckoutReceivableAndDepositSerializer,
    CheckoutReceivableAndWithdrawSerializer,
)
from receivables.api.v1.filters import ReceivablesFilter
from receivables.models import Receivable
from django.utils.translation import gettext_lazy as _
from datetime import datetime
from core.utils.jalali import jalali_date


class PortfolioReceivablesViewSet(
    BasePortfolioViewMixin, PortfolioExcelExporterViewMixin, ReadOnlyModelViewSet
):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReceivablesFilter
    pagination_class = CarteraPageNumberPagination
    exporter = ReceivableExcelExporter
    exported_file_name_prefix = _('Receivable-Export')

    def get_file_name(self) -> str:
        file_name = _('Receivable-Export')
        min_date_str = self.request.query_params.get('min_date')
        max_date_str = self.request.query_params.get('max_date')
        if min_date_str:
            min_date = jalali_date(
                datetime.strptime(min_date_str, DATE_STR_FORMAT).date()
            )
            file_name += _('-from-{min_date}').format(min_date=min_date)
        if max_date_str:
            max_date = jalali_date(
                datetime.strptime(max_date_str, DATE_STR_FORMAT).date()
            )
            file_name += _('-to-{max_date}').format(max_date=max_date)

        return f'{file_name}.xlsx'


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

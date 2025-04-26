from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin
from rest_framework.viewsets import ReadOnlyModelViewSet
from core.paginators import CarteraPageNumberPagination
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
    start_date_kwarg = 'min_date'
    end_date_kwarg = 'max_date'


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

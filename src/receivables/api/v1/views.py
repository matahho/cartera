from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView, RetrieveAPIView, GenericAPIView
from rest_framework.mixins import UpdateModelMixin

from core.paginators import CarteraPageNumberPagination
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.serializers import (
    ReceivableSerializer,
    CheckoutReceivableAndDepositSerializer,
    CheckoutReceivableAndWithdrawSerializer,
)
from receivables.filters import ReceivablesFilter
from receivables.models import Receivable


class PortfolioReceivablesListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReceivablesFilter
    pagination_class = CarteraPageNumberPagination


class PortfolioReceivablesRetrieveAPIView(BasePortfolioViewMixin, RetrieveAPIView):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.all()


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

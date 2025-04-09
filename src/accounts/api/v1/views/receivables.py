from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from core.paginators import CarteraPageNumberPagination
from receivables.api.v1.serializers import ReceivableSerializer
from receivables.api.v1.filters import ReceivablesFilter
from receivables.models import Receivable


class PortfolioManagerReceivablesListAPIView(ListAPIView):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReceivablesFilter
    pagination_class = CarteraPageNumberPagination

    def get_queryset(self):
        return Receivable.objects.filter(
            portfolio__portfolio_manager=self.request.user,
        )

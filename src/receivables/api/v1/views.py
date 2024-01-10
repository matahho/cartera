from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.api.v1.serializers import ReceivableSerializer
from receivables.filters import ReceivablesFilter
from receivables.models import Receivable


class PortfolioReceivablesListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = ReceivableSerializer
    queryset = Receivable.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReceivablesFilter

    def get_queryset(self):
        return Receivable.objects.filter(portfolio=self.request.portfolio)

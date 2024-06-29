from rest_framework.generics import RetrieveAPIView
from actions.api.v1.serializers.aggregated_debtor_creditor_serializers import (
    AggregatedDebtorCreditorSerializer,
)

from portfolios.models import Portfolio


class AggregatedDebtorCreditorAPIView(RetrieveAPIView):
    serializer_class = AggregatedDebtorCreditorSerializer
    lookup_field = 'uuid'
    lookup_url_kwarg = 'portfolio_uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

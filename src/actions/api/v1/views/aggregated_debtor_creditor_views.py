from rest_framework.generics import RetrieveAPIView

from accounts.permissions import HasCarteraAccess
from actions.api.v1.serializers.aggregated_debtor_creditor_serializers import (
    AggregatedDebtorCreditorSerializer,
)
from portfolios.api.permissions import HasCorrectPortfolioAccess

from portfolios.models import Portfolio


class AggregatedDebtorCreditorAPIView(RetrieveAPIView):
    serializer_class = AggregatedDebtorCreditorSerializer
    lookup_field = 'uuid'
    lookup_url_kwarg = 'portfolio_uuid'
    permission_classes = [HasCarteraAccess, HasCorrectPortfolioAccess]

    def get_queryset(self):
        return Portfolio.objects.filter(id=self.request.portfolio.id)

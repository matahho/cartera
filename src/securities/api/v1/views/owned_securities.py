from rest_framework.generics import ListAPIView

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security, SecurityChange


class OwnedSecuritiesListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = SecurityMinimalSerializer
    queryset = Security.objects.all()

    def get_queryset(self):
        owned_securities = (
            SecurityChange.objects.filter(
                portfolio=self.request.portfolio,
            )
            .distinct('security')
            .select_related('security')
        )
        return [sec_change.security for sec_change in owned_securities]

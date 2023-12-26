from rest_framework.viewsets import ModelViewSet

from portfolios.api.v1.serializers import PortfolioSerializer
from portfolios.models import Portfolio


class PortfolioViewSet(ModelViewSet):
    serializer_class = PortfolioSerializer
    lookup_url_kwarg = 'portfolio_uuid'
    lookup_field = 'uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

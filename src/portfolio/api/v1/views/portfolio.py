from rest_framework.viewsets import ModelViewSet

from portfolio.api.v1.serializers import PortfolioSerializer
from portfolio.models import Portfolio


class PortfolioViewSet(ModelViewSet):
    # TODO add permission classes here after user auth
    serializer_class = PortfolioSerializer
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

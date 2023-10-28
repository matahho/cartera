from rest_framework.viewsets import ModelViewSet

from portfolio.api.v1.serializers import PortfolioSerializer
from portfolio.api.v1.serializers.portfolio import PortfolioDetailedSerializer
from portfolio.models import Portfolio


class PortfolioViewSet(ModelViewSet):
    serializer_class = PortfolioSerializer
    lookup_url_kwarg = 'portfolio_uuid'
    lookup_field = 'uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PortfolioDetailedSerializer
        return super().get_serializer_class()

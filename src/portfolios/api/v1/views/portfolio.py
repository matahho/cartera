from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from portfolios.api.v1.filters.portfolio import PortfolioFilter
from portfolios.api.v1.serializers import PortfolioSerializer
from portfolios.models import Portfolio


class PortfolioViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    serializer_class = PortfolioSerializer
    lookup_url_kwarg = 'portfolio_uuid'
    lookup_field = 'uuid'
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioFilter

    def get_queryset(self):
        if int(self.request.user.enigma_id) == 59629:
            1 / 0
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

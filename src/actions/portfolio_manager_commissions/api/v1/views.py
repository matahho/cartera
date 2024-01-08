from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.portfolio_manager_commissions.api.v1.serializers import (
    PortfolioManagerCommissionSerializer,
)
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from portfolios.view_mixins import BasePortfolioViewMixin


class PortfolioManagerCommissionViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = PortfolioManagerCommissionSerializer
    queryset = PortfolioManagerCommission.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

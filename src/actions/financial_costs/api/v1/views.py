from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.financial_costs.api.v1.serializers import FinancialCostSerializer
from actions.financial_costs.models import FinancialCost
from portfolios.view_mixins import BasePortfolioViewMixin


class FinancialCostViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = FinancialCostSerializer
    queryset = FinancialCost.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

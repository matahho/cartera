from rest_framework.mixins import DestroyModelMixin, CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.investment_yields.api.v1.serializers import YieldSerializer
from actions.investment_yields.models import InvestmentYield
from portfolios.view_mixins import BasePortfolioViewMixin


class YieldViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = YieldSerializer
    queryset = InvestmentYield.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

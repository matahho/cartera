from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.buys.api.v1.serializers import BuySerializer
from actions.buys.models import Buy
from portfolios.view_mixins import BasePortfolioViewMixin


class BuyViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = BuySerializer
    queryset = Buy.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

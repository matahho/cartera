from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.sales.api.v1.serializers import SaleSerializer
from actions.sales.models import Sale
from portfolios.view_mixins import BasePortfolioViewMixin


class SaleViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = SaleSerializer
    queryset = Sale.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

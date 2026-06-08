from rest_framework.mixins import (
    CreateModelMixin,
    DestroyModelMixin,
    ListModelMixin,
    UpdateModelMixin,
    RetrieveModelMixin,
)
from rest_framework.viewsets import GenericViewSet

from commissions.cashbacks.api.v1.serializers.cashback import CashbackSerializer
from commissions.cashbacks.models import Cashback
from portfolios.view_mixins import BasePortfolioViewMixin


class CashbackViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    ListModelMixin,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
    RetrieveModelMixin,
):
    serializer_class = CashbackSerializer
    queryset = Cashback.objects.all().order_by('start_date')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'id'

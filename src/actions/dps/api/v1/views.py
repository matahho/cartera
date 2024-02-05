from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.dps.api.v1.serializers import DPSSerializer
from actions.dps.models import DPS
from portfolios.view_mixins import BasePortfolioViewMixin


class DPSViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = DPSSerializer
    queryset = DPS.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

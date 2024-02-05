from rest_framework import viewsets, mixins

from actions.capital_raise.api.v1.serializers import CapitalRaiseSerializer
from actions.capital_raise.models import CapitalRaise
from portfolios.view_mixins import BasePortfolioViewMixin


class CapitalRaiseViewSet(
    BasePortfolioViewMixin,
    viewsets.GenericViewSet,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = CapitalRaiseSerializer
    queryset = CapitalRaise.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

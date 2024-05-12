from rest_framework import viewsets, mixins

from actions.capital_raise.api.v1.serializers import (
    CapitalRaiseSerializer,
    CapitalRaiseRegistrationSerializer,
)
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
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


class CapitalRaiseRegistrationViewSet(
    BasePortfolioViewMixin,
    viewsets.GenericViewSet,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = CapitalRaiseRegistrationSerializer
    queryset = CapitalRaiseRegistration.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

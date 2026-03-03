from rest_framework import viewsets, mixins

from actions.capital_raise.api.v1.serializers import (
    CapitalRaiseSerializer,
    CapitalRaiseRegistrationSerializer,
    CapitalRaiseUpdateSerializer,
)
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from portfolios.view_mixins import BasePortfolioViewMixin


class CapitalRaiseViewSet(
    BasePortfolioViewMixin,
    viewsets.GenericViewSet,
    mixins.UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    queryset = CapitalRaise.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return CapitalRaiseUpdateSerializer
        return CapitalRaiseSerializer


class CapitalRaiseRegistrationViewSet(
    BasePortfolioViewMixin,
    viewsets.GenericViewSet,
    mixins.DestroyModelMixin,
):
    serializer_class = CapitalRaiseRegistrationSerializer
    queryset = CapitalRaiseRegistration.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

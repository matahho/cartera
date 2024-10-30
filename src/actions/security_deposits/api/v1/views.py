from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.security_deposits.api.v1.serializers import (
    SecurityDepositCreateSerializer,
    SecurityDepositUpdateSerializer,
)
from actions.security_deposits.models import SecurityDeposit
from portfolios.view_mixins import BasePortfolioViewMixin


class SecurityDepositViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = SecurityDepositCreateSerializer
    queryset = SecurityDeposit.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return SecurityDepositUpdateSerializer
        return super().get_serializer_class()

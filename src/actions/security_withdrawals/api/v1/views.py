from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.security_withdrawals.api.v1.serializers import (
    SecurityWithdrawalCreateSerializer,
    SecurityWithdrawalUpdateSerializer,
)
from actions.security_withdrawals.models import SecurityWithdrawal
from portfolios.view_mixins import BasePortfolioViewMixin


class SecurityWithdrawalViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = SecurityWithdrawalCreateSerializer
    queryset = SecurityWithdrawal.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return SecurityWithdrawalUpdateSerializer
        return super().get_serializer_class()

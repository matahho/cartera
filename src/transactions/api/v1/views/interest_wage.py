from rest_framework.viewsets import ModelViewSet

from transactions.api.v1.serializers import (
    InterestWageSerializer,
    UpdateInterestWageSerializer
)
from transactions.models import InterestWage


class InterestWageViewSet(ModelViewSet):

    def get_serializer_class(self):
        if self.request.method == 'PUT':
            return UpdateInterestWageSerializer
        else:
            return InterestWageSerializer

    def get_queryset(self):
        return InterestWage.objects.filter(portfolio__user_id=self.request.user.id)

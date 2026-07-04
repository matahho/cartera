from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from brokers.api.v1.filters import BrokerFilter
from brokers.api.v1.serializers.broker import BrokerSerializer
from brokers.models import Broker


class BrokerViewSet(GenericViewSet, mixins.ListModelMixin):
    serializer_class = BrokerSerializer
    queryset = (
        Broker.objects.exclude(name__isnull=True).exclude(name='').order_by('name')
    )
    filter_backends = [DjangoFilterBackend]
    filterset_class = BrokerFilter

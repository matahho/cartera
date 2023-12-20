from rest_framework.viewsets import ReadOnlyModelViewSet

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import SecurityAggregation


class SecurityViewSet(BasePortfolioViewMixin, ReadOnlyModelViewSet):
    serializer_class = SecuritySerializer
    queryset = SecurityAggregation.objects.all().select_related(
        'security_performance',
        'security',
    )
    lookup_field = 'security__enigma_id'

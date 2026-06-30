from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import SecurityFilterSerializer
from securities.models import SecurityFilter


class SecurityFilterViewSet(
    BasePortfolioViewMixin,
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    serializer_class = SecurityFilterSerializer
    lookup_field = 'uuid'
    lookup_url_kwarg = 'security_filter_uuid'
    queryset = SecurityFilter.objects.filter().prefetch_related('securities')

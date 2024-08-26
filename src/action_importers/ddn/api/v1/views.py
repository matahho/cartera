from rest_framework.mixins import RetrieveModelMixin, ListModelMixin
from rest_framework.viewsets import GenericViewSet

from action_importers.ddn.api.v1.serializers import DDNImportRequestSerializer
from action_importers.ddn.models import DDNImportRequest
from portfolios.view_mixins import BasePortfolioViewMixin


class DDNImportRequestsViewSet(
    BasePortfolioViewMixin, GenericViewSet, RetrieveModelMixin, ListModelMixin
):
    serializer_class = DDNImportRequestSerializer
    queryset = DDNImportRequest.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'id'

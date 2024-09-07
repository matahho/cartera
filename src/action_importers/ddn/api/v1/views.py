from rest_framework.mixins import RetrieveModelMixin, ListModelMixin, CreateModelMixin
from rest_framework.parsers import MultiPartParser
from rest_framework.viewsets import GenericViewSet

from action_importers.ddn.api.v1.serializers import (
    DDNImportRequestSerializer,
    DDNImportRequestWithErrorsSerializer,
)
from action_importers.ddn.models import DDNImportRequest
from portfolios.view_mixins import BasePortfolioViewMixin


class DDNImportRequestsViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    RetrieveModelMixin,
    ListModelMixin,
    CreateModelMixin,
):
    serializer_class = DDNImportRequestSerializer
    queryset = DDNImportRequest.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
    parser_classes = (MultiPartParser,)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DDNImportRequestWithErrorsSerializer
        return super().get_serializer_class()

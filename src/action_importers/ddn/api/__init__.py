from django.db import transaction
from rest_framework.mixins import (
    RetrieveModelMixin,
    ListModelMixin,
    CreateModelMixin,
    DestroyModelMixin,
)
from rest_framework.parsers import MultiPartParser
from rest_framework.viewsets import GenericViewSet

from action_importers.ddn.api.v1.serializers import (
    DDNImportRequestSerializer,
    DDNImportRequestWithErrorsAndWarningsSerializer,
)
from action_importers.ddn.models import DDNImportRequest
from actions.models import BaseAction
from portfolios.view_mixins import BasePortfolioViewMixin


class DDNImportRequestsViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    RetrieveModelMixin,
    ListModelMixin,
    CreateModelMixin,
    DestroyModelMixin,
):
    serializer_class = DDNImportRequestSerializer
    queryset = DDNImportRequest.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
    parser_classes = (MultiPartParser,)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DDNImportRequestWithErrorsAndWarningsSerializer
        return super().get_serializer_class()

    def perform_destroy(self, instance):
        with transaction.atomic():
            BaseAction.objects.filter(tracing_number=instance.uuid).delete()
            super().perform_destroy(instance)

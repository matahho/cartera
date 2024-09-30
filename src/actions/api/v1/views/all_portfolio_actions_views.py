from django.conf import settings
from django.utils import translation
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from actions.api.filters import AllActionsFilter
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination
from portfolios.view_mixins import BasePortfolioViewMixin


class AllPortfolioActionsListAPIView(BasePortfolioViewMixin, ListAPIView):
    queryset = BaseAction.objects.all().order_by('datetime', 'created')
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter

    def list(self, request, *args, **kwargs):
        translation.activate(settings.ACTION_DESCRIPTION_LANGUAGE_CODE)
        response = super().list(request, *args, **kwargs)
        translation.deactivate_all()
        return response

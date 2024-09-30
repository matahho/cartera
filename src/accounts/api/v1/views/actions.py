from django.conf import settings
from django.utils import translation
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from accounts.api.filters import PortfolioManagerAllActionsFilter
from accounts.api.v1.serializers.actions import GeneralPortfolioManagerActionSerializer
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination


class AllPortfolioManagerActionsListAPIView(ListAPIView):
    queryset = BaseAction.objects.all().order_by('datetime', 'created')
    serializer_class = GeneralPortfolioManagerActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioManagerAllActionsFilter

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio__portfolio_manager=self.request.user)

    def list(self, request, *args, **kwargs):
        translation.activate(settings.ACTION_DESCRIPTION_LANGUAGE_CODE)
        response = super().list(request, *args, **kwargs)
        translation.deactivate_all()
        return response

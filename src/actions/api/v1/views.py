from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView, RetrieveAPIView
from actions.api.filters import AllActionsFilter
from actions.api.v1.serializers import (
    GeneralPortfolioActionSerializer,
    AggregatedDebtorCreditorSerializer,
)
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination
from portfolios.models import Portfolio
from portfolios.view_mixins import BasePortfolioViewMixin


class AllPortfolioActionsListAPIView(BasePortfolioViewMixin, ListAPIView):
    queryset = BaseAction.objects.all().order_by('datetime', 'created')
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter


class AggregatedDebtorCreditorAPIView(RetrieveAPIView):
    serializer_class = AggregatedDebtorCreditorSerializer
    lookup_field = 'uuid'
    lookup_url_kwarg = 'portfolio_uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

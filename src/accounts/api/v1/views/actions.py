from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from accounts.api.filters import PortfolioManagerAllActionsFilter
from accounts.api.v1.serializers.actions import GeneralPortfolioManagerActionSerializer
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination


class AllPortfolioManagerActionsListAPIView(AggregatedTradeListModelMixin, ListAPIView):
    queryset = BaseAction.objects.all().order_by('-datetime', '-created')
    serializer_class = GeneralPortfolioManagerActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioManagerAllActionsFilter
    aggregate_trades_kwargs = 'aggregate_trades'
    prefetch_balance_change = False

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio__portfolio_manager=self.request.user).annotate(
            balance_change=Coalesce(
                Sum('balance_changes__change_amount'),
                Value(0, output_field=FloatField()),
            )
        )

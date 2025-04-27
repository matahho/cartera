from django.forms import NullBooleanField
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from accounts.api.filters import PortfolioManagerAllActionsFilter
from accounts.api.v1.serializers.actions import GeneralPortfolioManagerActionSerializer
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination


class AllPortfolioManagerActionsListAPIView(ListAPIView, AggregatedTradeListModelMixin):
    queryset = BaseAction.objects.all().order_by('-datetime', '-created')
    serializer_class = GeneralPortfolioManagerActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioManagerAllActionsFilter
    aggregate_trades_kwargs = 'aggregate_trades'
    prefetch_balance_change = False

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio__portfolio_manager=self.request.user)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='aggregate_trades',
                location=OpenApiParameter.QUERY,
                description='Aggregate all proper trades',
                required=False,
                type=bool,
            )
        ]
    )
    def get(self, request, *args, **kwargs):
        if self._is_aggregated_trades():
            queryset = self.filter_queryset(self.get_queryset())
            aggregated_queryset = self.get_aggregated_trades_queryset(queryset)

            return self.all_portfolio_actions_with_aggregated_trades(
                aggregated_queryset
            )

        return super().list(request, *args, **kwargs)

    def _is_aggregated_trades(self):
        return (
            self.aggregate_trades_kwargs in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.aggregate_trades_kwargs]
            )
        )

    def all_portfolio_actions_with_aggregated_trades(self, queryset):
        page = self.paginate_queryset(queryset)
        if page is not None:
            page = self.create_trades_in_memory(page)
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.viewsets import GenericViewSet

from actions.api.filters import AllActionsFilter
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination
from portfolios.api.v1.views.export_mixins import PortfolioExcelExporterViewMixin
from portfolios.exporters.action_exporter import ActionExcelExporter
from portfolios.view_mixins import BasePortfolioViewMixin


class AllPortfolioActionsViewSet(
    BasePortfolioViewMixin,
    PortfolioExcelExporterViewMixin,
    AggregatedTradeListModelMixin,
    GenericViewSet,
):
    queryset = BaseAction.objects.all().order_by('-datetime', '-created')
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter
    exporter = ActionExcelExporter
    exported_file_name_prefix = 'Action-Export'

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .prefetch_related('balance_changes')
            .annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                )
            )
        )

    def _aggregate_sales_queryset(self, actions_queryset):
        aggregated_sales = super()._aggregate_sales_queryset(actions_queryset)
        return aggregated_sales.annotate(
            balance_change=Coalesce(
                Sum('balance_changes__change_amount'),
                Value(0, output_field=FloatField()),
            )
        )

    def _aggregate_buys_queryset(self, actions_queryset):
        aggregated_buys = super()._aggregate_buys_queryset(actions_queryset)
        return aggregated_buys.annotate(
            balance_change=Coalesce(
                Sum('balance_changes__change_amount'),
                Value(0, output_field=FloatField()),
            )
        )

    def _aggregate_non_trade_queryset(self, actions_queryset):
        non_trade_actions = super()._aggregate_non_trade_queryset(actions_queryset)
        return non_trade_actions.annotate(
            balance_change=Coalesce(
                Sum('balance_changes__change_amount'),
                Value(0, output_field=FloatField()),
            )
        )

from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.viewsets import GenericViewSet
from actions.api.filters import AllActionsFilter
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.models import BaseAction
from core.settings.base import DATE_STR_FORMAT
from core.paginators import CarteraPageNumberPagination
from portfolios.api.v1.views.export_mixins import PortfolioExcelExporterViewMixin
from actions.action_exporter import ActionExcelExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from datetime import datetime
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from core.utils.jalali import jalali_date
from django.utils.translation import gettext_lazy as _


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

    def get_file_name(self) -> str:
        file_name = _('Portfolio-actions-export')
        min_date_str = self.request.query_params.get('min_date')
        max_date_str = self.request.query_params.get('max_date')
        if min_date_str:
            min_date = jalali_date(
                datetime.strptime(min_date_str, DATE_STR_FORMAT).date()
            )
            file_name += _('-from-{min_date}').format(min_date=min_date)
        if max_date_str:
            max_date = jalali_date(
                datetime.strptime(max_date_str, DATE_STR_FORMAT).date()
            )
            file_name += _('-to-{max_date}').format(max_date=max_date)

        return f'{file_name}.xlsx'

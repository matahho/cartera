from dateutil import parser
from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.translation import gettext_noop
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.viewsets import GenericViewSet

from actions.api.filters.all_actions import AllActionsFilter
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.exporters.action_excel_exporter import ActionExcelExporter
from actions.exporters.action_pdf_exporter import ActionPDFExporter
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.view_mixins import BasePortfolioViewMixin


class AllPortfolioActionsViewSet(
    BasePortfolioViewMixin,
    AggregatedTradeListModelMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
):
    queryset = BaseAction.objects.all().order_by('-datetime', '-created')
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter
    excel_exporter = ActionExcelExporter
    pdf_exporter = ActionPDFExporter
    report_base_name = gettext_noop('Portfolio Actions Report')

    def get_queryset(self):
        qs = super().get_queryset()
        if not self._is_aggregated_trades():
            qs = qs.prefetch_related('balance_changes').annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                )
            )
        return qs

    def get_report_metadata(self):
        min_date_str = self.request.query_params.get('min_date')
        min_date = parser.isoparse(min_date_str).date() if min_date_str else None

        max_date_str = self.request.query_params.get('max_date')
        max_date = (
            parser.isoparse(max_date_str).date()
            if max_date_str
            else timezone.now().date()
        )
        meta = super().get_report_metadata()
        meta.update(
            {
                'from_date': min_date,
                'to_date': max_date,
            }
        )
        return meta

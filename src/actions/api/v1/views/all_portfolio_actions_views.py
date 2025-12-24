from django.db.models import Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.viewsets import GenericViewSet

from actions.exporters.action_pdf_exporter import ActionPDFExporter
from actions.api.filters import AllActionsFilter
from actions.api.trade_aggregator import AggregatedTradeListModelMixin
from actions.models import BaseAction
from core.paginators import CarteraPageNumberPagination
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from actions.exporters.action_excel_exporter import ActionExcelExporter
from portfolios.view_mixins import BasePortfolioViewMixin
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from django.utils.translation import gettext_noop
from dateutil import parser
from django.utils import timezone


class AllPortfolioActionsViewSet(
    BasePortfolioViewMixin,
    AggregatedTradeListModelMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
):
    queryset = (
        BaseAction.objects.all()
        .prefetch_subclasses_and_their_security_relations()
        .prefetch_related(
            'checkoutandwithdrawal',
            'checkoutanddeposit',
            'checkoutandwithdrawal__receivable__causal_action',
            'checkoutanddeposit__receivable__causal_action',
            'checkoutandwithdrawal__receivable__security',
            'checkoutanddeposit__receivable__security',
            'checkoutandwithdrawal__receivable__causal_action__dps',
            'checkoutanddeposit__receivable__causal_action__dps',
            'checkoutandwithdrawal__receivable__causal_action__receivabletransfer',
            'checkoutanddeposit__receivable__causal_action__receivabletransfer',
            'checkoutandwithdrawal__receivable__causal_action__stockrightdismissal',
            'checkoutanddeposit__receivable__causal_action__stockrightdismissal',
        )
        .order_by('-datetime', '-created')
    )
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter
    excel_exporter = ActionExcelExporter
    pdf_exporter = ActionPDFExporter
    report_base_name = gettext_noop('Portfolio Actions Report')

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

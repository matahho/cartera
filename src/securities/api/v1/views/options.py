import datetime
import logging

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_noop
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.option_analyzer import (
    OptionSecurityPerformanceSerializer,
)
from securities.exporters.option_excel_exporter import OptionExcelExporter
from securities.exporters.option_pdf_exporter import OptionPDFExporter
from securities.models.security import SecurityTypeChoices
from securities.security_performance_list import (
    get_all_option_performances_of_a_portfolio,
)

logger = logging.getLogger('django')


class PortfolioOptionsViewSet(
    BasePortfolioViewMixin,
    PortfolioExporterViewMixin,
    ListModelMixin,
    GenericViewSet,
):
    serializer_class = OptionSecurityPerformanceSerializer
    option_filter = Q(
        security__security_type__in=[
            SecurityTypeChoices.OPTION,
            SecurityTypeChoices.INSURER_OPTION,
        ]
    )
    target_date_kwarg = 'target_date'
    excel_exporter = OptionExcelExporter
    pdf_exporter = OptionPDFExporter
    report_base_name = gettext_noop('Option Report')

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
        ],
    )
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        response_data = sorted(response_data, key=lambda x: x['value'], reverse=True)
        return Response(response_data)

    def get_target_date_str(self):
        if (
            self.target_date_kwarg in self.request.GET
            and self.request.GET[self.target_date_kwarg]
        ):
            return self.request.GET[self.target_date_kwarg]
        return None

    def get_target_datetime(self):
        target_date_str = self.get_target_date_str()
        if target_date_str:
            return get_timezone_adjusted_max_datetime_of_a_date(target_date_str)
        return timezone.now()

    def get_queryset(self):
        target_datetime = self.get_target_datetime()
        return get_all_option_performances_of_a_portfolio(
            portfolio=self.request.portfolio,
            target_datetime=target_datetime,
            include_sold=False,
        )

    def get_serializer_context(self):
        target_date = timezone.now().date()
        target_date_str = self.get_target_date_str()
        if target_date_str:
            target_date = datetime.datetime.strptime(
                target_date_str, settings.DATE_STR_FORMAT
            ).date()
        context = super().get_serializer_context()

        context.update({'target_date': target_date})
        return context

    def get_report_metadata(self) -> dict:
        meta = super().get_report_metadata()
        meta.update(
            {
                'at_date': self.get_target_datetime().date(),
            }
        )
        return meta

    def get_exporter_extra_kwargs(self) -> dict:
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio,
            target_date=self.get_target_datetime(),
        )
        analyzer.calculate_all()
        return {
            'value_of_stocks_minus_commission': analyzer.nav_components.value_of_stocks_minus_commission,
            'aum_minus_commission': analyzer.nav_components.aum_minus_commission,
            'total_nav_minus_commission': analyzer.nav_components.total_nav_minus_commission,
        }

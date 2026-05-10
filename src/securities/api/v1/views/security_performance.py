import logging
from datetime import datetime

from django.conf import settings
from django.forms import NullBooleanField
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.translation import gettext_noop
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.decorators import action
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from silk.profiling.profiler import silk_profile

from accounts.auth import EnigmaAPIKeyAuthentication
from accounts.permissions import IPPermission
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.models import Portfolio
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.api.v1.serializers.security import (
    PortfolioSummarySerializer,
)
from securities.exporters.security_excel_exporter import SecurityExcelExporter
from securities.exporters.security_pdf_exporter import SecurityPDFExporter
from securities.security_performance_list import (
    get_all_security_performances_of_a_portfolio,
)

logger = logging.getLogger('django')


class SecurityViewSet(
    BasePortfolioViewMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
    ListModelMixin,
):
    serializer_class = SecuritySerializer
    excel_exporter = SecurityExcelExporter
    pdf_exporter = SecurityPDFExporter
    report_base_name = gettext_noop('Stock Portfolio Report')
    lookup_field = 'security__enigma_id'
    target_date_kwarg = 'target_date'
    include_sold_securities_kwarg = 'include_sold'
    allowed_ips = settings.ENIGMA_ALLOWED_IPS

    def _get_date(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None or date == timezone.now().date():
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return date

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='include_sold',
                location=OpenApiParameter.QUERY,
                description='Add sold securities',
                required=False,
                type=bool,
            ),
        ],
    )
    @silk_profile(name='Security Performance')
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        response_data = sorted(
            response_data, key=lambda x: x['performance']['value'], reverse=True
        )
        return Response(response_data)

    def get_queryset(self):
        return get_all_security_performances_of_a_portfolio(
            portfolio=self.request.portfolio,
            target_datetime=self._get_target_datetime(),
            include_sold=self._include_sold(),
        )

    def _include_sold(self):
        return (
            self.include_sold_securities_kwarg in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.include_sold_securities_kwarg]
            )
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'datetime': self._get_target_datetime()})
        return context

    def get_target_date_str(self):
        if (
            self.target_date_kwarg in self.request.GET
            and self.request.GET[self.target_date_kwarg]
        ):
            return self.request.GET[self.target_date_kwarg]
        return None

    def _get_target_datetime(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None or date == timezone.now().date():
            target_datetime = timezone.now()
        else:
            target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        return target_datetime

    def get_exporter_extra_kwargs(self) -> dict:
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio, target_date=self._get_target_datetime()
        )
        return {
            'value_of_securities_minus_commission': analyzer.nav_calculator.value_of_stocks_minus_commission,
            'aum_minus_commission': analyzer.nav_calculator.aum_minus_commission,
            'total_nav_minus_commission': analyzer.nav_calculator.total_nav_minus_commission,
        }

    def get_report_metadata(self) -> dict:
        meta = super().get_report_metadata()
        meta.update(
            {
                'at_date': self._get_target_datetime().date(),
            }
        )
        return meta

    @action(
        detail=False,
        methods=['get'],
        authentication_classes=[EnigmaAPIKeyAuthentication],
        permission_classes=[IPPermission],
        serializer_class=PortfolioSummarySerializer,
        url_path='summary',
        url_name='summary',
    )
    def summary(self, request, *args, **kwargs):
        portfolio_uuid = kwargs.get('portfolio_uuid')
        request.portfolio = get_object_or_404(Portfolio, uuid=portfolio_uuid)
        target_datetime = self._get_target_datetime()
        performances = self.get_queryset()
        portfolio_performance_analyzer = PortfolioPerformanceAnalyzer(
            request.portfolio, target_date=target_datetime
        )

        serializer = PortfolioSummarySerializer(
            {
                'aum': portfolio_performance_analyzer.nav_calculator.aum,
                'securities': performances,
                'name': request.portfolio.name,
            },
            context={'datetime': target_datetime},
        )
        return Response(serializer.data)

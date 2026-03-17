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

from accounts.auth import EnigmaAPIKeyAuthentication
from accounts.permissions import IPPermission
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.models import Portfolio
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.api.v1.serializers.security import (
    PortfolioSummarySerializer,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.exporters.security_excel_exporter import SecurityExcelExporter
from securities.exporters.security_pdf_exporter import SecurityPDFExporter
from securities.models.security import SecurityTypeChoices
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.security_aggregation import SecurityAggregation
from securities.repository import SecurityRepository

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

    def _get_datetime(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None or date == timezone.now().date():
            target_datetime = timezone.now()
        else:
            target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        return target_datetime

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
        if self.target_date_kwarg in self.request.GET:
            return self._get_queryset_for_a_date(self._get_datetime())
        return self._get_queryset_for_a_date(timezone.now())

    def _get_queryset_for_a_date(self, target_datetime):
        owned_stocks_dict = SecurityAggregation.get_tradable_and_non_tradable_stocks_of_a_portfolio_for_a_datetime(
            datetime=target_datetime,
            portfolio=self.request.portfolio,
            include_sold=self._include_sold(),
        )
        owned_security_list = SecurityRepository().get_many_by_id(
            owned_stocks_dict.keys()
        )

        owned_security_objs = {item.enigma_id: item for item in owned_security_list}
        (
            snapshot_dict,
            snapshots_rehydrated_at,
        ) = self._get_snapshots_and_min_rehydration_datetime(target_datetime)

        security_performances = []
        securities_without_up_to_date_snapshot_map = {}
        for enigma_id, security in owned_security_objs.items():
            snapshot = snapshot_dict.get(enigma_id)
            if not snapshot:
                securities_without_up_to_date_snapshot_map[enigma_id] = security
            else:
                performance = snapshot
                security_performances.append(performance)

        if securities_without_up_to_date_snapshot_map:
            stock_action_map = self._get_stock_action_map(
                [
                    sec
                    for sec in securities_without_up_to_date_snapshot_map.values()
                    if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
                ],
                target_datetime,
            )

            stock_right_action_map = self._get_stock_right_action_map(
                [
                    sec
                    for sec in securities_without_up_to_date_snapshot_map.values()
                    if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
                ],
                target_datetime,
            )
        for enigma_id, security in securities_without_up_to_date_snapshot_map.items():
            if security.security_type == SecurityTypeChoices.STOCK_RIGHT:
                actions_qs = stock_right_action_map.get(security.id)
            else:
                actions_qs = stock_action_map.get(security.id)
            analyzer = PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=self.request.portfolio,
                base_actions_qs=actions_qs,
                update_snapshot=True,
            )
            performance = analyzer.calculate_all()
            security_performances.append(performance)

        return security_performances

    def _include_sold(self):
        return (
            self.include_sold_securities_kwarg in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.include_sold_securities_kwarg]
            )
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'datetime': self._get_datetime()})
        return context

    def _get_snapshots_and_min_rehydration_datetime(self, target_datetime):
        snapshots_rehydrated_at = self.request.portfolio.get_min_rehydration_datetime()
        snapshots_dict = PortfolioSecurityAnalyzerMongoRepository().get_all_latest_snapshots_of_a_portfolio(
            target_date=target_datetime.date(),
            min_rehydration_datetime=snapshots_rehydrated_at,
            portfolio=self.request.portfolio,
        )

        return snapshots_dict, snapshots_rehydrated_at

    def _get_stock_action_map(self, stocks, target_datetime):
        stock_actions = StockQueryUtils.get_related_actions_for_a_portfolio(
            portfolio=self.request.portfolio,
            securities_with_trade_market=[
                sec
                for sec in stocks
                if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime=target_datetime,
        )

        stock_action_map = dict()
        for item in stock_actions:
            try:
                sec = StockQueryUtils.get_related_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning("Invalid action for stock '%s'", item)
                continue
            if sec.id in stock_action_map:
                stock_action_map[sec.id].append(item)
            else:
                stock_action_map[sec.id] = [item]
        return stock_action_map

    def _get_stock_right_action_map(self, stock_rights, target_datetime):
        stock_right_actions = StockRightQueryUtils.get_related_actions_for_a_portfolio(
            portfolio=self.request.portfolio,
            securities_with_trade_market=[
                sec
                for sec in stock_rights
                if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime=target_datetime,
        )

        stock_right_action_map = dict()
        for item in stock_right_actions:
            try:
                sec = StockRightQueryUtils.get_related_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning(f'Invalid action for stock right {item}')
                continue
            if sec.id in stock_right_action_map:
                stock_right_action_map[sec.id].append(item)
            else:
                stock_right_action_map[sec.id] = [item]
        return stock_right_action_map

    def get_target_date_str(self):
        if (
            self.target_date_kwarg in self.request.GET
            and self.request.GET[self.target_date_kwarg]
        ):
            return self.request.GET[self.target_date_kwarg]
        return None

    def _get_target_datetime(self):
        target_date_str = self.get_target_date_str()
        if target_date_str:
            return get_timezone_adjusted_max_datetime_of_a_date(target_date_str)
        return timezone.now()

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
        performances = self._get_queryset_for_a_date(target_datetime)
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

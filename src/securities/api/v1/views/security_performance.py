from datetime import datetime
from django.conf import settings
from django.db.models import Sum
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.decorators import action
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from actions.buys.models import Buy
from actions.security_deposits.models import SecurityDeposit
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.exporters.security_pdf_exporter import SecurityPDFExporter
from securities.models import (
    SecurityAggregation,
    SecurityWithTradeMarket,
)
from securities.exporters.security_excel_exporter import SecurityExcelExporter
from securities.models.security import SecurityTypeChoices
from securities.performance_utils import get_security_performance_for_a_datetime
from securities.api.v1.serializers.security import (
    SecuritySummarySerializer,
    PortfolioSummarySerializer,
)
from accounts.permissions import IPPermission
from accounts.auth import EnigmaAPIKeyAuthentication
from portfolios.models import Portfolio
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_noop

from securities.stock_query_utils import (
    get_stock_related_actions_of_a_portfolio,
    get_stock_security_of_action,
)
from securities.stock_right_query_utils import (
    get_stock_right_related_actions_of_a_portfolio,
    get_stock_right_security_of_action,
)
import logging

from securities.utils import get_security_sales_dict_of_a_portfolio

logger = logging.getLogger('django')


class SecurityViewSet(
    BasePortfolioViewMixin,
    PortfolioExporterViewMixin,
    GenericViewSet,
    ListModelMixin,
):
    serializer_class = SecuritySerializer
    queryset = SecurityAggregation.objects.all().select_related(
        'security_performance',
        'security',
    )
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

        owned_security_list = SecurityWithTradeMarket.objects.filter(
            id__in=owned_stocks_dict.keys()
        ).prefetch_related('underwrite_detail', 'fund_detail')

        owned_security_objs = {item.enigma_id: item for item in owned_security_list}
        total_spent = self._get_total_spent(
            security_ids=[security.id for security in owned_security_objs.values()],
            target_datetime=target_datetime,
        )
        (
            snapshot_dict,
            snapshots_rehydrated_at,
        ) = self._get_snapshots_and_min_rehydration_datetime(target_datetime)
        stock_action_map = self._get_stock_action_map(
            [
                sec
                for sec in owned_security_list
                if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime,
        )

        stock_right_action_map = self._get_stock_right_action_map(
            [
                sec
                for sec in owned_security_list
                if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime,
        )

        security_performances = []
        sales_dict = get_security_sales_dict_of_a_portfolio(
            portfolio=self.request.portfolio,
            target_datetime=target_datetime,
            security_ids=[security.id for security in owned_security_objs.values()],
        )
        for enigma_id, security in owned_security_objs.items():
            if security.security_type == SecurityTypeChoices.STOCK_RIGHT:
                actions_qs = stock_right_action_map.get(security.id)
            else:
                actions_qs = stock_action_map.get(security.id)
            security_performances.append(
                get_security_performance_for_a_datetime(
                    self.request.portfolio,
                    security,
                    target_datetime,
                    snapshot=snapshot_dict.get(enigma_id),
                    snapshots_rehydrated_at=snapshots_rehydrated_at,
                    total_spent=total_spent.get(security.id, 0),
                    tradable_volume=owned_stocks_dict[security.id]['tradable_volume'],
                    non_tradable_volume=owned_stocks_dict[security.id][
                        'non_tradable_volume'
                    ],
                    base_actions_qs=actions_qs,
                    sales=sales_dict.get(security.id),
                    update_snapshots=True,
                )
            )

        aggregations = [
            security_performance.security_aggregation
            for security_performance in security_performances
        ]

        return aggregations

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
            max_datetime=target_datetime,
            min_rehydration_datetime=snapshots_rehydrated_at,
            portfolio=self.request.portfolio,
        )

        return snapshots_dict, snapshots_rehydrated_at

    def _get_total_spent(self, security_ids, target_datetime):
        bought_value = (
            Buy.objects.filter(
                portfolio=self.request.portfolio,
                datetime__lte=target_datetime,
                security_id__in=security_ids,
            )
            .order_by('security_id')
            .values('security_id')
            .annotate(total_spent=Sum('total_value'))
            or []
        )

        deposit_value = (
            SecurityDeposit.objects.filter(
                portfolio=self.request.portfolio,
                datetime__lte=target_datetime,
                security_id__in=security_ids,
            )
            .order_by('security_id')
            .values('security_id')
            .annotate(total_spent=Sum('total_paid_amount'))
            or []
        )
        data = {}
        for item in [*bought_value, *deposit_value]:
            data[item['security_id']] = (
                data.get(item['security_id'], 0) + item['total_spent']
            )
        return data

    def _get_stock_action_map(self, stocks, target_datetime):
        stock_actions = get_stock_related_actions_of_a_portfolio(
            portfolio=self.request.portfolio,
            stock_security_with_trade_market=[
                sec
                for sec in stocks
                if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime=target_datetime,
        )

        stock_action_map = dict()
        for item in stock_actions:
            try:
                sec = get_stock_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning("Invalid action for stock '%s'", item)
                continue
            if sec.id in stock_action_map:
                stock_action_map[sec.id].append(item)
            else:
                stock_action_map[sec.id] = [item]
        return stock_action_map

    def _get_stock_right_action_map(self, stock_rights, target_datetime):
        stock_right_actions = get_stock_right_related_actions_of_a_portfolio(
            portfolio=self.request.portfolio,
            stock_right_security_with_trade_market=[
                sec
                for sec in stock_rights
                if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime=target_datetime,
        )

        stock_right_action_map = dict()
        for item in stock_right_actions:
            try:
                sec = get_stock_right_security_of_action(item)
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
        serializer_class=SecuritySummarySerializer,
        url_path='summary',
        url_name='summary',
    )
    def summary(self, request, *args, **kwargs):
        portfolio_uuid = kwargs.get('portfolio_uuid')
        request.portfolio = get_object_or_404(Portfolio, uuid=portfolio_uuid)
        target_datetime = self._get_target_datetime()
        security_aggregations = self._get_queryset_for_a_date(target_datetime)
        portfolio_performance_analyzer = PortfolioPerformanceAnalyzer(
            request.portfolio, target_date=target_datetime
        )

        serializer = PortfolioSummarySerializer(
            {
                'aum': portfolio_performance_analyzer.nav_calculator.aum,
                'securities': security_aggregations,
            },
            context={'datetime': target_datetime},
        )
        return Response(serializer.data)

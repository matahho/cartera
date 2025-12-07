import zoneinfo
from datetime import datetime
from rest_framework.decorators import action
from django.conf import settings
from django.db.models import Sum, Prefetch
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from securities.exporters.security_pdf_exporter import SecurityPDFExporter
from xtra.base_exporter import BaseExcelExporter
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from actions.buys.models import Buy
from actions.models import BaseAction
from actions.security_deposits.models import SecurityDeposit
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import (
    SecurityAggregation,
    Security,
    SecurityMarketChangeLog,
)
from securities.exporters.security_exporter import SecurityExcelExporter
from securities.performance_utils import get_security_performance_for_a_datetime
from core.utils.jalali import jalali_date
from xtra.base_pdf_exporter import BasePDFExporter
from django.utils.translation import gettext_lazy as _
from securities.api.v1.serializers.security import (
    SecuritySummarySerializer,
    PortfolioSummarySerializer,
)
from accounts.permissions import IPPermission
from accounts.auth import EnigmaAPIKeyAuthentication
from portfolios.models import Portfolio
from django.shortcuts import get_object_or_404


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
    exported_file_name_prefix = 'Security-Report'
    exported_pdf_title = _('Detailed-Security-Report')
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
        owned_stocks_dict = SecurityAggregation.get_traded_stocks_for_a_datetime(
            datetime=target_datetime,
            filter_kwargs={'portfolio': self.request.portfolio},
            include_sold=self._include_sold(),
        )

        owned_stocks_security_objs = Security.objects.filter(
            enigma_id__in=owned_stocks_dict.keys()
        ).prefetch_related(
            Prefetch(
                'market_change_logs',
                queryset=SecurityMarketChangeLog.objects.order_by(
                    'security_id', '-date'
                ),
                to_attr='trade_markets',
            ),
            'underwrite_detail',
        )

        owned_stocks_security_objs = {
            item.enigma_id: item for item in owned_stocks_security_objs
        }
        total_spent = self._get_total_spent(
            security_ids=[
                security.id for security in owned_stocks_security_objs.values()
            ],
            target_datetime=target_datetime,
        )
        snapshot_dict = self._get_snapshots(target_datetime)
        security_performances = [
            get_security_performance_for_a_datetime(
                self.request.portfolio,
                security,
                target_datetime,
                snapshot=snapshot_dict.get(enigma_id),
                total_spent=total_spent.get(security.id, 0),
            )
            for enigma_id, security in owned_stocks_security_objs.items()
        ]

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

    def _get_snapshots(self, target_datetime):
        latest_action = (
            BaseAction.objects.filter(
                portfolio=self.request.portfolio, datetime__lte=target_datetime
            )
            .order_by('-created')
            .first()
        )
        if latest_action:
            min_rehydration_datetime = latest_action.created
        else:
            min_rehydration_datetime = datetime(
                1, 1, 1, 0, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

        last_deletion_time = self.request.portfolio.last_action_deletion_datetime
        if last_deletion_time:
            min_rehydration_datetime = max(
                [min_rehydration_datetime, last_deletion_time]
            )
        snapshots_dict = PortfolioSecurityAnalyzerMongoRepository().get_all_latest_snapshots_of_a_portfolio(
            max_datetime=target_datetime,
            min_rehydration_datetime=min_rehydration_datetime,
            portfolio=self.request.portfolio,
        )

        return snapshots_dict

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

    def get_excel_exporter(self, filtered_qs) -> BaseExcelExporter:
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio, target_date=self._get_target_datetime()
        )
        return self.excel_exporter(
            queryset=filtered_qs,
            value_of_securities_minus_commission=analyzer.nav_calculator.value_of_stocks_minus_commission,
            aum_minus_commission=analyzer.nav_calculator.aum_minus_commission,
            total_nav_minus_commission=analyzer.nav_calculator.total_nav_minus_commission,
            target_date=self._get_target_datetime(),
        )

    def get_pdf_exporter(self, serialized_data) -> BasePDFExporter:
        analyzer = PortfolioPerformanceAnalyzer(
            self.request.portfolio, target_date=self._get_target_datetime()
        )
        return self.pdf_exporter(
            serialized_data=serialized_data,
            value_of_securities_minus_commission=analyzer.nav_calculator.value_of_stocks_minus_commission,
            aum_minus_commission=analyzer.nav_calculator.aum_minus_commission,
            total_nav_minus_commission=analyzer.nav_calculator.total_nav_minus_commission,
            title=self.get_pdf_title(),
        )

    def get_file_name(self) -> str:
        return '{prefix}-{target_date}'.format(
            prefix=self.exported_file_name_prefix,
            target_date=jalali_date(self._get_date()),
        )

    def get_pdf_title(self):
        return '{prefix}-{target_date}'.format(
            prefix=self.exported_pdf_title,
            target_date=jalali_date(self._get_date()).replace('-', '/'),
        )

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

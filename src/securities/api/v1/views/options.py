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
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.api.v1.serializers.option_analyzer import (
    OptionSecurityPerformanceSerializer,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.exporters.option_excel_exporter import OptionExcelExporter
from securities.exporters.option_pdf_exporter import OptionPDFExporter
from securities.models import (
    SecurityWithTradeMarket,
)
from securities.models.security import SecurityTypeChoices
from securities.price_v2 import Price
from securities.query_utils.options_query_utils import (
    OptionQueryUtils,
)
from securities.security_aggregation import SecurityAggregation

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
        price = Price()
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], self.get_target_datetime().date()
            )
        response_data = sorted(response_data, key=lambda x: x['value'], reverse=True)
        return Response(response_data)

    def get_target_date_str(self):
        if (
            self.target_date_kwarg in self.request.GET
            and self.request.GET[self.target_date_kwarg]
        ):
            return self.request.GET[self.target_date_kwarg]
        return None

    def _sort_and_update_serialized_data(self, serialized_data):
        response_data = self._insert_close_price_to_response(
            serialized_data=serialized_data
        )
        sorted_response_data = sorted(
            response_data, key=lambda x: x['value'], reverse=True
        )
        return sorted_response_data

    def _insert_close_price_to_response(self, serialized_data):
        price = Price()
        for item in serialized_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], self.get_target_datetime().date()
            )
        return serialized_data

    def get_target_datetime(self):
        target_date_str = self.get_target_date_str()
        if target_date_str:
            return get_timezone_adjusted_max_datetime_of_a_date(target_date_str)
        return timezone.now()

    def get_queryset(self):
        target_datetime = self.get_target_datetime()
        owned_stocks_dict = (
            SecurityAggregation.get_volume_of_options_of_a_portfolio_for_a_datetime(
                datetime=target_datetime,
                portfolio=self.request.portfolio,
                include_sold=False,
            )
        )

        owned_options_security_objs = SecurityWithTradeMarket.objects.filter(
            id__in=owned_stocks_dict.keys()
        )

        (
            snapshot_dict,
            min_rehydration_datetime,
        ) = self._get_snapshots_and_min_rehydration_datetime(target_datetime)
        actions = OptionQueryUtils.get_related_actions_for_a_portfolio(
            portfolio=self.request.portfolio,
            securities_with_trade_market=owned_options_security_objs,
            target_datetime=target_datetime,
        )
        action_map = dict()
        for item in actions:
            try:
                sec = OptionQueryUtils.get_related_security_of_action(item)
            except InvalidActionTypeForTargetSecurity:
                logger.warning(f'Invalid Action Type for option {item}')
                continue
            if sec.id in action_map:
                action_map[sec.id].append(item)
            else:
                action_map[sec.id] = [item]

        option_performances = []
        for option_with_trade_market in owned_options_security_objs:
            performance = snapshot_dict.get(option_with_trade_market.enigma_id)
            if not performance:
                performance = PortfolioSecurityAnalyzer(
                    target_datetime=target_datetime,
                    security=option_with_trade_market,
                    portfolio=self.request.portfolio,
                    base_actions_qs=action_map[option_with_trade_market.id],
                    update_snapshot=True,
                ).calculate_all()
            option_performances.append(performance)

        return option_performances

    def _get_snapshots_and_min_rehydration_datetime(self, target_datetime):
        min_rehydration_datetime = self.request.portfolio.get_min_rehydration_datetime()
        snapshots_dict = PortfolioSecurityAnalyzerMongoRepository().get_all_latest_snapshots_of_a_portfolio(
            target_date=target_datetime.date(),
            min_rehydration_datetime=min_rehydration_datetime,
            portfolio=self.request.portfolio,
        )

        return snapshots_dict, min_rehydration_datetime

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
        return {
            'value_of_stocks_minus_commission': analyzer.nav_calculator.value_of_stocks_minus_commission,
            'aum_minus_commission': analyzer.nav_calculator.aum_minus_commission,
            'total_nav_minus_commission': analyzer.nav_calculator.total_nav_minus_commission,
        }

import datetime

from django.conf import settings
from django.utils.translation import gettext_noop, gettext
from rest_framework.exceptions import ValidationError
from rest_framework.mixins import ListModelMixin
from rest_framework.viewsets import GenericViewSet

from core.exceptions import InvalidDateFormatError
from core.utils.jalali import jalali_date
from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from portfolios.api.v1.views.export_mixins import PortfolioExporterViewMixin
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.strategies.mapping import get_performance_strategy_class
from securities.api.v1.serializers.security_performance import (
    SecurityPerformanceForValueTrendSerializer,
)
from securities.exceptions import InvalidSecurityIDError
from securities.exporters.value_trend_excel_exporter import ValueTrendExcelExporter
from securities.exporters.value_trend_pdf_exporter import ValueTrendPDFExporter
from securities.reports.trends.value_trend import SecurityValueTrend
from securities.repository import SecurityRepository
from xtra.exporters.utils.persian import to_persian_digits


class SecurityValueTrendViewSet(
    BasePortfolioViewMixin, PortfolioExporterViewMixin, GenericViewSet, ListModelMixin
):
    serializer_class = SecurityPerformanceForValueTrendSerializer
    pdf_exporter = ValueTrendPDFExporter
    excel_exporter = ValueTrendExcelExporter
    report_base_name = gettext_noop('Security Value Trend Report')

    def get_queryset(self):
        security_id = self.kwargs.get('security_id')
        start_date_str = self.request.query_params.get('start_date')
        if not start_date_str:
            raise ValidationError({'start_date': 'this field is required'})
        try:
            start_date = datetime.datetime.strptime(
                start_date_str, settings.DATE_STR_FORMAT
            ).date()
        except ValueError:
            raise InvalidDateFormatError

        end_date_str = self.request.query_params.get('end_date')
        if not end_date_str:
            raise ValidationError({'end_date': 'this field is required'})
        try:
            end_date = datetime.datetime.strptime(
                end_date_str, settings.DATE_STR_FORMAT
            ).date()
        except ValueError:
            raise InvalidDateFormatError

        security_with_trade_market = SecurityRepository().get_by_enigma_id(security_id)
        if not security_with_trade_market:
            raise InvalidSecurityIDError

        start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        end_datetime = get_timezone_adjusted_max_datetime_of_a_date(end_date)
        if start_datetime >= end_datetime:
            raise ValidationError({'end_date': 'end_date must be after start_date'})
        strategy_class = get_performance_strategy_class(security_with_trade_market)
        performance_strategy = strategy_class(
            filter_kwargs={'portfolio': self.request.portfolio},
            target_datetime=end_datetime,
            security=security_with_trade_market,
        )
        return SecurityValueTrend(
            security_with_trade_market=security_with_trade_market,
            portfolio=self.request.portfolio,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            performance_strategy=performance_strategy,
        ).get_trend()

    def _get_start_date(self):
        start_date_str = self.request.query_params.get('start_date')
        return datetime.datetime.strptime(
            start_date_str, settings.DATE_STR_FORMAT
        ).date()

    def _get_end_date(self):
        end_date_str = self.request.query_params.get('end_date')
        return datetime.datetime.strptime(end_date_str, settings.DATE_STR_FORMAT).date()

    def get_report_metadata(self) -> dict:
        meta = super().get_report_metadata()
        meta.update(
            {
                'from_date': self._get_start_date(),
                'to_date': self._get_end_date(),
                'security_name': SecurityRepository()
                .get_by_enigma_id(self.kwargs.get('security_id'))
                .symbol,
            }
        )
        return meta

    def get_report_title(self) -> str:
        metadata = self.get_report_metadata()
        title = gettext(self.report_base_name)

        if security_name := metadata.get('security_name'):
            title += gettext(' security {security_name}').format(
                security_name=security_name
            )
        if from_date := metadata.get('from_date'):
            title += gettext(' from date {date}').format(
                date=jalali_date(from_date, delimiter='/')
            )
        if to_date := metadata.get('to_date'):
            title += gettext(' to date {date}').format(
                date=jalali_date(to_date, delimiter='/')
            )
        if settings.LANGUAGE_CODE == 'fa':
            title = to_persian_digits(title)

        return title

import datetime

from django.conf import settings
from django.http import Http404
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, get_object_or_404

from core.exceptions import InvalidDateFormatError
from core.utils.time import (
    get_timezone_adjusted_min_datetime_of_a_date,
    get_timezone_adjusted_max_datetime_of_a_date,
)
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.strategies.mapping import get_performance_strategy_class
from securities.api.v1.serializers.volume_trend import VolumeTrendSerializer
from securities.exceptions import InvalidSecurityIDError
from securities.models import SecurityWithTradeMarket
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)
from securities.trends.volume_trend import SecurityVolumeTrend


class SecurityVolumeTrendAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = VolumeTrendSerializer
    queryset = SecurityPerformanceWithDateTime.objects.all()

    def _get_start_date(self):
        start_date_str = self.request.query_params.get('start_date')
        if not start_date_str:
            raise ValidationError({'start_date': 'this field is required'})

        try:
            return datetime.datetime.strptime(
                start_date_str, settings.DATE_STR_FORMAT
            ).date()
        except ValueError:
            raise InvalidDateFormatError

    def _get_end_date(self):
        end_date_str = self.request.query_params.get('end_date')
        if not end_date_str:
            raise ValidationError({'end_date': 'this field is required'})
        try:
            return datetime.datetime.strptime(
                end_date_str, settings.DATE_STR_FORMAT
            ).date()
        except ValueError:
            raise InvalidDateFormatError

    def get_queryset(self):
        security_id = self.kwargs.get('security_id')
        start_date = self._get_start_date()
        end_date = self._get_end_date()

        try:
            security_with_trade_market = get_object_or_404(
                SecurityWithTradeMarket.objects.all(), enigma_id=security_id
            )
        except Http404:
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
        return SecurityVolumeTrend(
            security_with_trade_market=security_with_trade_market,
            portfolio=self.request.portfolio,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            performance_strategy=performance_strategy,
        ).get_trend()

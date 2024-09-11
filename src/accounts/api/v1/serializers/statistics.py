from typing import Union

from django.conf import settings
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from accounts.models import PortfolioManagerStatistics
from actions.models import BaseAction
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.serializers.mixins import DistributionMixin
from securities.models import SecurityAggregation, SecurityChange
from xtra.market_data import get_market_index_return_for_a_day


class PortfolioManagerStatisticsSerializer(
    serializers.ModelSerializer, DistributionMixin
):
    portfolio_manager = serializers.HiddenField(default=CurrentUserDefault())
    value_of_securities_minus_commission = serializers.SerializerMethodField()
    value_of_securities = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioManagerStatistics
        fields = (
            'portfolio_manager',
            'industry_distribution',
            'security_distribution',
            'aum',
            'aum_minus_commission',
            'balance',
            'total_nav',
            'total_nav_minus_commission',
            'value_of_securities',
            'value_of_securities_minus_commission',
            'twrr',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
            'value_of_receivables',
        )

    def _get_aggregation_queryset(self, **queryset_kwargs):
        max_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.instance.date.strftime(settings.DATE_STR_FORMAT)
        )
        changes = SecurityChange.objects.filter(
            portfolio__portfolio_manager=CurrentUserDefault()(self),
            datetime__lte=max_datetime,
        ).distinct('security', 'portfolio')

        return [
            SecurityAggregation(
                portfolio=change.portfolio,
                security=change.security,
                total_tradable_volume=SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
                    security=change.security,
                    portfolio=change.portfolio,
                    target_datetime=max_datetime,
                ),
                total_non_tradable_volume=SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
                    security=change.security,
                    portfolio=change.portfolio,
                    target_datetime=max_datetime,
                ),
            )
            for change in changes
        ]

    def get_value_of_securities_minus_commission(self, obj) -> int:
        return obj.value_of_securities - obj.stocks_sale_commission

    def get_value_of_securities(self, obj) -> int:
        return obj.value_of_securities


class PortfolioManagerPerformanceSerializer(serializers.ModelSerializer):
    market_index_return = serializers.SerializerMethodField()
    market_index_return_of_period = serializers.SerializerMethodField()
    twrr = serializers.DecimalField(max_digits=36, decimal_places=2)
    twrr_of_period = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioManagerStatistics
        fields = (
            'date',
            'market_index_return',
            'market_index_return_of_period',
            'aum',
            'twrr',
            'total_nav',
            'twrr_of_period',
        )

    def get_market_index_return(self, obj):
        return 0
        portfolio_start_date = self._get_start_date_of_portfolio(obj.portfolio_manager)
        return round(
            get_market_index_return_for_a_day(portfolio_start_date, obj.date), 2
        )

    def get_market_index_return_of_period(self, obj):
        return 0
        start_of_period = self._get_start_date_of_chart(obj.portfolio_manager)
        return round(get_market_index_return_for_a_day(start_of_period, obj.date), 2)

    def _get_start_date_of_chart(self, portfolio_manager):
        if self.context.get('start_date'):
            return self.context.get('start_date')
        return self._get_start_date_of_portfolio(portfolio_manager)

    def _get_start_date_of_portfolio(self, portfolio_manager):
        first_stat = PortfolioManagerStatistics.objects.filter(
            portfolio_manager=portfolio_manager
        ).first()
        if first_stat:
            return first_stat.date

        first_action = BaseAction.objects.filter(
            portfolio__portfolio_manager=portfolio_manager
        ).first()
        return (
            first_action.datetime.date()
            if first_action
            else portfolio_manager.created.date()
        )

    def get_twrr_of_period(self, obj) -> Union[float, None]:
        if obj.twrr is None:
            return None
        twrr = obj.twrr - self.context.get('start_twrr', 0)
        return round(twrr, 2)

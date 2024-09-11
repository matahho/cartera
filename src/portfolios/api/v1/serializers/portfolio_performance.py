import logging
from typing import Union
from rest_framework import serializers
from actions.models import BaseAction
from portfolios.models import PortfolioStatistics
from xtra.market_data import get_market_index_return_for_a_day

logger = logging.getLogger('django')


class PortfolioPerformanceSerializer(serializers.ModelSerializer):
    market_index_return = serializers.SerializerMethodField()
    market_index_return_of_period = serializers.SerializerMethodField()
    twrr = serializers.DecimalField(max_digits=36, decimal_places=2)
    mwrr = serializers.DecimalField(max_digits=36, decimal_places=2)
    twrr_of_period = serializers.SerializerMethodField()
    mwrr_of_period = serializers.SerializerMethodField()
    nav_per_unit = serializers.SerializerMethodField()
    nav_minus_commission_per_unit = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioStatistics
        fields = (
            'date',
            'market_index_return',
            'market_index_return_of_period',
            'nav_per_unit',
            'nav_minus_commission_per_unit',
            'aum',
            'twrr',
            'mwrr',
            'units',
            'total_nav',
            'twrr_of_period',
            'mwrr_of_period',
        )

    def get_market_index_return(self, obj):
        return 0
        portfolio_start_date = self._get_start_date_of_portfolio(obj.portfolio)
        try:
            return round(
                get_market_index_return_for_a_day(portfolio_start_date, obj.date) or 0,
                2,
            )
        except Exception as e:
            logger.error(e)

    def _get_start_date_of_chart(self, portfolio):
        if self.context.get('start_date'):
            return self.context.get('start_date')
        return self._get_start_date_of_portfolio(portfolio)

    def get_market_index_return_of_period(self, obj):
        return 0
        start_of_period = self._get_start_date_of_chart(obj.portfolio)
        try:
            return round(
                get_market_index_return_for_a_day(start_of_period, obj.date) or 0, 2
            )
        except Exception as e:
            logger.exception(e)

    def _get_start_date_of_portfolio(self, portfolio):
        first_stat = PortfolioStatistics.objects.filter(portfolio=portfolio).first()
        if first_stat:
            return first_stat.date
        first_action = BaseAction.objects.filter(portfolio=portfolio).first()
        return (
            first_action.datetime.date() if first_action else portfolio.created.date()
        )

    def get_mwrr_of_period(self, obj) -> Union[float, None]:
        if obj.mwrr is None:
            return None
        mwrr = obj.mwrr - self.context.get('start_mwrr', 0)
        return round(mwrr, 2)

    def get_twrr_of_period(self, obj) -> Union[float, None]:
        if obj.twrr is None:
            return None
        twrr = obj.twrr - self.context.get('start_twrr', 0)
        return round(twrr, 2)

    def get_nav_per_unit(self, obj: PortfolioStatistics) -> float:
        return obj.total_nav / obj.units if obj.units else obj.INITIAL_NAV_PER_UNIT

    def get_nav_minus_commission_per_unit(self, obj: PortfolioStatistics) -> float:
        return (
            obj.total_nav_minus_commission / obj.units
            if obj.units
            else obj.INITIAL_NAV_PER_UNIT
        )

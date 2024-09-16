import logging
from typing import Union

from rest_framework import serializers

from portfolios.models import PortfolioStatistics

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
        # should be filled outside serializer
        return None

    def get_market_index_return_of_period(self, obj):
        # should be filled outside serializer
        return None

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

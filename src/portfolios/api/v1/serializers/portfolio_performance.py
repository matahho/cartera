import datetime
import logging
from typing import Union

from rest_framework import serializers

from portfolios.models import PortfolioStatistics
from xtra.coin_and_usd_cache_service import CoinAndUSDData

logger = logging.getLogger('django')


class PortfolioPerformanceSerializer(serializers.ModelSerializer):
    market_index_return = serializers.SerializerMethodField()
    market_index_return_of_period = serializers.SerializerMethodField()
    twrr_of_period = serializers.SerializerMethodField()
    mwrr_of_period = serializers.SerializerMethodField()
    nav_per_unit = serializers.SerializerMethodField()
    nav_minus_commission_per_unit = serializers.SerializerMethodField()
    aum = serializers.IntegerField()
    total_nav = serializers.IntegerField()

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
            'average_capital',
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
        return mwrr

    def get_twrr_of_period(self, obj) -> Union[float, None]:
        if obj.twrr is None:
            return None
        twrr = ((obj.twrr + 1) / (self.context.get('start_twrr', 0) + 1)) - 1

        return twrr

    def get_nav_per_unit(self, obj: PortfolioStatistics) -> int:
        return int(obj.total_nav / obj.units if obj.units else obj.INITIAL_NAV_PER_UNIT)

    def get_nav_minus_commission_per_unit(self, obj: PortfolioStatistics) -> int:
        return int(
            obj.total_nav_minus_commission / obj.units
            if obj.units
            else obj.INITIAL_NAV_PER_UNIT
        )


class PortfolioPerformanceWithAllMarketIndicesSerializer(
    PortfolioPerformanceSerializer
):
    market_overall_index_return = serializers.SerializerMethodField()
    market_overall_index_return_of_period = serializers.SerializerMethodField()
    market_equal_weighted_index_return = serializers.SerializerMethodField()
    market_equal_weighted_index_return_of_period = serializers.SerializerMethodField()
    market_free_float_indicator_return = serializers.SerializerMethodField()
    market_free_float_indicator_return_of_period = serializers.SerializerMethodField()
    market_no_duplicate_indicator_return = serializers.SerializerMethodField()
    market_no_duplicate_indicator_return_of_period = serializers.SerializerMethodField()
    market_enigma_indicator_return = serializers.SerializerMethodField()
    market_enigma_indicator_return_of_period = serializers.SerializerMethodField()
    bahar_azadi_coin_return = serializers.SerializerMethodField()
    bahar_azadi_coin_return_of_period = serializers.SerializerMethodField()
    free_usd_return = serializers.SerializerMethodField()
    free_usd_return_of_period = serializers.SerializerMethodField()
    nima_usd_return = serializers.SerializerMethodField()
    nima_usd_return_of_period = serializers.SerializerMethodField()
    free_usd_aum = serializers.SerializerMethodField()
    nima_usd_aum = serializers.SerializerMethodField()
    average_capital_of_period = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioStatistics
        fields = PortfolioPerformanceSerializer.Meta.fields + (
            'market_overall_index_return',
            'market_overall_index_return_of_period',
            'market_equal_weighted_index_return',
            'market_equal_weighted_index_return_of_period',
            'market_free_float_indicator_return',
            'market_free_float_indicator_return_of_period',
            'market_no_duplicate_indicator_return',
            'market_no_duplicate_indicator_return_of_period',
            'market_enigma_indicator_return',
            'market_enigma_indicator_return_of_period',
            'bahar_azadi_coin_return',
            'bahar_azadi_coin_return_of_period',
            'free_usd_return',
            'free_usd_return_of_period',
            'nima_usd_return',
            'nima_usd_return_of_period',
            'free_usd_aum',
            'nima_usd_aum',
            'average_capital_of_period',
        )

    def get_average_capital_of_period(self, obj) -> int:
        return getattr(obj, 'average_capital_of_period', None)

    def get_market_overall_index_return(self, obj):
        # should be filled outside serializer
        return None

    def get_market_overall_index_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_market_equal_weighted_index_return(self, obj):
        # should be filled outside serializer
        return None

    def get_market_equal_weighted_index_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_market_free_float_indicator_return(self, obj):
        # should be filled outside serializer
        return None

    def get_market_free_float_indicator_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_market_no_duplicate_indicator_return(self, obj):
        # should be filled outside serializer
        return None

    def get_market_no_duplicate_indicator_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_market_enigma_indicator_return(self, obj):
        # should be filled outside serializer
        return None

    def get_market_enigma_indicator_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_bahar_azadi_coin_return(self, obj):
        # should be filled outside serializer
        return None

    def get_bahar_azadi_coin_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_free_usd_return(self, obj):
        # should be filled outside serializer
        return None

    def get_free_usd_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def get_nima_usd_return(self, obj):
        # should be filled outside serializer
        return None

    def get_nima_usd_return_of_period(self, obj):
        # should be filled outside serializer
        return None

    def _get_coin_and_usd_obj_from_context(self, date: datetime.date):
        coin_and_usd_data = self.context.get('coin_and_usd_data')
        if coin_and_usd_data is None:
            logger.warning(
                "Missing 'coin_and_usd_data' in serializer context for date %s. Falling back to defaults.",
                date,
            )
            return CoinAndUSDData(
                date=date, free_usd=None, nima_usd=None, bahar_azadi_coin=None
            )
        try:
            return coin_and_usd_data[date]
        except (KeyError, TypeError, AttributeError) as e:
            logger.warning(
                'Failed to fetch coin/USD data for date %s from context: %s (%s). Falling back to defaults.',
                date,
                str(e),
                type(e).__name__,
            )
            return CoinAndUSDData(
                date=date, free_usd=None, nima_usd=None, bahar_azadi_coin=None
            )

    def get_free_usd_aum(self, obj):
        free_usd_price = self._get_coin_and_usd_obj_from_context(date=obj.date).free_usd
        if free_usd_price is not None and free_usd_price > 0:
            return obj.aum / free_usd_price
        return None

    def get_nima_usd_aum(self, obj):
        nima_usd_price = self._get_coin_and_usd_obj_from_context(date=obj.date).nima_usd
        if nima_usd_price is not None and nima_usd_price > 0:
            return obj.aum / nima_usd_price
        return None

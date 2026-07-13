import logging
from bisect import bisect_right
from collections import defaultdict

from actions.models import ActionTypeChoice, TradeTypeChoices
from commissions.default_commissions import DEFAULT_COMMISSIONS
from commissions.models import (
    TradeCommission,
    EnergyMarketCommodityChoices,
    CommodityMarketCommodityChoices,
    underwrite_asset_type,
)
from commissions.models.trade_commission import COMMISSION_FIELDS
from core.singleton import SingletonMetaClass
from securities.exceptions import (
    NotTradeError,
    CommissionDoesNotExists,
)
from securities.models import SecurityWithTradeMarket
from securities.models.fund_details import FundTypeChoices, FundDetail
from securities.models.market_change_log import MarketChoice
from securities.models.security import SecurityTypeChoices, OPTION_TYPES
from xtra.ttl_cache import ttl_cache

logger = logging.getLogger('django')

CAPACITY_SYMBOL_KEYWORD = 'ظرفیت'
GOLD_COIN_SYMBOL_KEYWORD = 'سکه'


class CommissionCalculatorWithCache(metaclass=SingletonMetaClass):

    @ttl_cache(ttl_in_seconds=60 * 10, max_size=1)
    def _get_commission_index(self):
        buckets = defaultdict(list)
        for commission in list(TradeCommission.objects.all().order_by('-start_date')):
            key = (
                commission.trade_type,
                commission.trade_market,
                commission.asset_type,
            )
            buckets[key].append(commission)
        index = {}
        for key, commissions_instances_descending in buckets.items():
            commissions_instances_ascending = list(
                reversed(commissions_instances_descending)
            )
            start_dates_asc = [c.start_date for c in commissions_instances_ascending]
            index[key] = (commissions_instances_ascending, start_dates_asc)
        return index

    def get_commission_rate_breakdown(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
    ):
        try:
            trade_commission = self._get_trade_commission_object(
                security_with_trade_market, action_type, date
            )
        except CommissionDoesNotExists:
            trade_commission = DEFAULT_COMMISSIONS.get(
                security_with_trade_market.security_type, DEFAULT_COMMISSIONS['default']
            )[action_type]

        return trade_commission.retrieve_commission_rate_breakdown_from_db()

    def get_commission_amount_breakdown_with_sign(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
        total_traded_value,
    ):
        try:
            trade_commission = self._get_trade_commission_object(
                security_with_trade_market, action_type, date
            )
        except CommissionDoesNotExists:
            trade_commission = DEFAULT_COMMISSIONS.get(
                security_with_trade_market.security_type, DEFAULT_COMMISSIONS['default']
            )[action_type]

        amount_breakdown_without_sign = self._calculate_amount_breakdown(
            trade_commission=trade_commission, total_traded_value=total_traded_value
        )

        sign = -1 if action_type == ActionTypeChoice.SALE else 1

        return {
            key: sign * value for key, value in amount_breakdown_without_sign.items()
        }

    def calculate_commission_amount_with_sign(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
        trade_value,
    ):
        commission_amount_breakdown = self.get_commission_amount_breakdown_with_sign(
            security_with_trade_market, action_type, date, trade_value
        )
        return float(sum(commission_amount_breakdown.values()))

    @ttl_cache(ttl_in_seconds=60 * 10, max_size=1000)
    def calculate_commission_absolute_rate(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
    ):
        commission_rate_breakdown = self.get_commission_rate_breakdown(
            security_with_trade_market, action_type, date
        )
        return float(abs(sum(commission_rate_breakdown.values())))

    def _calculate_amount_breakdown(
        self, trade_commission: TradeCommission, total_traded_value
    ):
        total_traded_value = abs(total_traded_value)
        amount_breakdown = {}

        for item in COMMISSION_FIELDS:
            rate = getattr(trade_commission, f'{item}_rate')
            cap = getattr(trade_commission, f'{item}_cap')
            amount_breakdown[f'{item}_commission_amount'] = int(
                min(total_traded_value * rate, cap)
            )

        amount_breakdown['tax_commission_amount'] = int(
            total_traded_value * trade_commission.tax_rate
        )
        return amount_breakdown

    @ttl_cache(ttl_in_seconds=60 * 10, max_size=1000)
    def _get_trade_commission_object(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
    ) -> TradeCommission:
        if action_type not in [ActionTypeChoice.BUY, ActionTypeChoice.SALE]:
            raise NotTradeError
        market = self._validate_market(
            security_with_trade_market,
            security_with_trade_market.get_trade_market(date),
        )
        asset_type = self.get_commission_asset_type_of_a_security(
            security_with_trade_market, market, date
        )
        bucket = self._get_commission_index().get((action_type, market, asset_type))
        if bucket is not None:
            commissions_asc, start_dates_asc = bucket
            idx = bisect_right(start_dates_asc, date) - 1
            if idx >= 0:
                return commissions_asc[idx]
        raise CommissionDoesNotExists(
            f'commission for this combination does not exits, '
            f'security: {security_with_trade_market} -- trade type: {action_type} -- date: {date}'
        )

    def get_commission_asset_type_of_a_security(
        self, security: SecurityWithTradeMarket, market, date
    ):
        if security.security_type == SecurityTypeChoices.FUND:
            return self._get_fund_asset_type(security)
        if security.security_type == SecurityTypeChoices.COMMODITY:
            return self._get_commodity_asset_type(security, market)
        underwrite_detail = getattr(security, 'underwrite_detail', None)
        not_converted_yet = (
            underwrite_detail and underwrite_detail.conversion_date > date
        )
        if not_converted_yet:
            return underwrite_asset_type[0]
        return security.security_type

    def _get_fund_asset_type(self, security):
        try:
            return security.fund_detail.fund_type
        except FundDetail.DoesNotExist:
            return FundTypeChoices.MUTUAL_FUND

    def _get_commodity_asset_type(self, security, market):
        if market == MarketChoice.ENERGY:
            return self._get_energy_market_commodity_asset_type(security)

        if market == MarketChoice.COMMODITY:
            return self._get_commodity_market_commodity_asset_type(security)
        return security.security_type

    def _get_energy_market_commodity_asset_type(self, security):
        if CAPACITY_SYMBOL_KEYWORD in security.symbol:
            return EnergyMarketCommodityChoices.CAPACITY_ENERGY_COMMODITY
        return EnergyMarketCommodityChoices.NORMAL_ENERGY_COMMODITY

    def _get_commodity_market_commodity_asset_type(self, security):
        if GOLD_COIN_SYMBOL_KEYWORD in security.symbol:
            return CommodityMarketCommodityChoices.GOLD_COIN_COMMODITY
        return CommodityMarketCommodityChoices.NON_GOLD_COIN_COMMODITY

    def _validate_market(self, security, market):
        # TODO
        """
        Disclaimer: This method may look funny because it only returns Bourse in every condition,
        but in order to preserve the logic of how we get to it, we developed this method as is.
        The efficient and clean solution involves a complex lookup that should be looked into later.
        """
        if market == MarketChoice.DERIVATIVE:
            if security.security_type in [*OPTION_TYPES, SecurityTypeChoices.FUTURE]:
                # for now bourse and fara bourse has same exact commission for options and futures, this should change
                # later if there is a difference between two
                return MarketChoice.BOURSE
            if security.security_type == SecurityTypeChoices.BOND:
                # For some reason every security with this condition is from Bourse market
                return MarketChoice.BOURSE
        return market

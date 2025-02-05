import logging

from actions.models import ActionTypeChoice, TradeTypeChoices
from commissions.models import (
    TradeCommission,
    EnergyMarketCommodityChoices,
    CommodityMarketCommodityChoices,
    underwrite_asset_type,
)
from securities.exceptions import NotTradeError, CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket
from securities.models.fund_details import FundTypeChoices, FundDetail
from securities.models.market_change_log import MarketChoice
from securities.models.security import SecurityTypeChoices, OPTION_TYPES
from securities.models.underwrite_details import UnderwriteDetails

logger = logging.getLogger('django')
DEFAULT_COMMISSIONS = {
    SecurityTypeChoices.STOCK: {
        ActionTypeChoice.BUY: 0.003712,
        ActionTypeChoice.SALE: 0.0088,
    },
    SecurityTypeChoices.STOCK_RIGHT: {
        ActionTypeChoice.BUY: 0.003712,
        ActionTypeChoice.SALE: 0.0088,
    },
    SecurityTypeChoices.FUND: {
        ActionTypeChoice.BUY: 0.00116,
        ActionTypeChoice.SALE: 0.0011875,
    },
    SecurityTypeChoices.OPTION: {
        ActionTypeChoice.BUY: 0.00103,
        ActionTypeChoice.SALE: 0.00103,
    },
    SecurityTypeChoices.INSURER_OPTION: {
        ActionTypeChoice.BUY: 0.00103,
        ActionTypeChoice.SALE: 0.00103,
    },
    SecurityTypeChoices.FUTURE: {
        ActionTypeChoice.BUY: 0.00108,
        ActionTypeChoice.SALE: 0.00108,
    },
    SecurityTypeChoices.COMMODITY: {
        ActionTypeChoice.BUY: 0.0024,
        ActionTypeChoice.SALE: 0.00024,
    },
    SecurityTypeChoices.BOND: {
        ActionTypeChoice.BUY: 0.000725,
        ActionTypeChoice.SALE: 0.000725,
    },
    SecurityTypeChoices.LOAN: {
        ActionTypeChoice.BUY: 0.0049,
        ActionTypeChoice.SALE: 0.0024,
    },
    'default': {ActionTypeChoice.BUY: 0.003712, ActionTypeChoice.SALE: 0.0088},
}

CAPACITY_SYMBOL_KEYWORD = 'ظرفیت'
GOLD_COIN_SYMBOL_KEYWORD = 'سکه'


class CommissionCalculatorWithCache:
    def __init__(self):
        self.commissions_cache = list(
            TradeCommission.objects.all().order_by('-start_date')
        )

    def get_commission_amount_with_sign(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
        trade_value,
        today_trade_value_before_this_trade,
    ):
        trade_commission = self._get_trade_commission_object(
            security_with_trade_market, action_type, date
        )

        return trade_commission.get_total_commission_amount(
            trade_value, today_trade_value_before_this_trade
        ) * (-1 if action_type == ActionTypeChoice.SALE else 1)

    def get_commission_absolute_rate(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
    ):
        trade_commission = self._get_trade_commission_object(
            security_with_trade_market, action_type, date
        )

        return trade_commission.get_total_rate()

    def _get_trade_commission_object(
        self,
        security_with_trade_market: SecurityWithTradeMarket,
        action_type: ActionTypeChoice | TradeTypeChoices,
        date,
    ):
        if action_type not in [ActionTypeChoice.BUY, ActionTypeChoice.SALE]:
            raise NotTradeError
        market = self._validate_market(
            security_with_trade_market,
            security_with_trade_market.get_trade_market(date),
        )
        asset_type = self.get_commission_asset_type_of_a_security(
            security_with_trade_market, market, date
        )
        commission_match_conditions = [
            lambda x: x.trade_type == action_type,
            lambda x: x.trade_market == market,
            lambda x: x.start_date <= date,
            lambda x: x.asset_type == asset_type,
        ]
        try:
            commission = next(
                item
                for item in self.commissions_cache
                if all([condition(item) for condition in commission_match_conditions])
            )
        except StopIteration:
            raise CommissionDoesNotExists(
                f'commission for this combination does not exits, '
                f'security: {security_with_trade_market} -- trade type: {action_type} -- date: {date}'
            )
        return commission

    def get_commission_asset_type_of_a_security(
        self, security: SecurityWithTradeMarket, market, date
    ):
        if security.security_type == SecurityTypeChoices.FUND:
            return self._get_fund_asset_type(security)
        if security.security_type == SecurityTypeChoices.COMMODITY:
            return self._get_commodity_asset_type(security, market)
        underwrite_detail = UnderwriteDetails.objects.filter(security=security).first()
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
            logger.exception(f'Fund Detail for security {security} not found')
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

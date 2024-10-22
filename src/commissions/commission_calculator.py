from actions.models import ActionTypeChoice, TradeTypeChoices
from commissions.models import TradeCommission
from securities.exceptions import NotTradeError, CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket
from securities.models.security import SecurityTypeChoices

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
        if action_type not in [ActionTypeChoice.BUY, ActionTypeChoice.SALE]:
            raise NotTradeError
        market = security_with_trade_market.get_trade_market(date)
        commission_match_conditions = [
            lambda x: x.trade_type == action_type,
            lambda x: x.trade_market == market,
            lambda x: x.start_date <= date,
            lambda x: x.asset_type
            == self.get_commission_asset_type_of_a_security(security_with_trade_market),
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

        return commission.get_total_commission_amount(
            trade_value, today_trade_value_before_this_trade
        ) * (-1 if action_type == ActionTypeChoice.SALE else 1)

    def get_commission_asset_type_of_a_security(self, security):
        return security.security_type

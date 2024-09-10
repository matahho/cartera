from datetime import datetime

from securities.exceptions import NotTradeError
from securities.models.security import SecurityTypeChoices
from actions.models import ActionTypeChoice
from securities.models.security import Security


commission = {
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


def get_commission_rate_with_sign(
    security: Security, action_type: ActionTypeChoice, date=datetime.today().date()
):
    if action_type not in [ActionTypeChoice.BUY, ActionTypeChoice.SALE]:
        raise NotTradeError
    security_commission = commission.get(security.security_type, commission['default'])
    return security_commission.get(action_type, 0) * (
        -1 if action_type == ActionTypeChoice.BUY else 1
    )

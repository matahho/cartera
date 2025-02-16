from itertools import chain
from operator import attrgetter

from django.db.models import Q

from actions.buys.models import Buy
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.models.security import OPTION_TYPES


def get_portfolio_derivative_actions(portfolio):
    common_filter = Q(
        portfolio=portfolio,
        security__security_type__in=OPTION_TYPES,
    )
    buys = Buy.objects.filter(common_filter)
    sales = Sale.objects.filter(common_filter)
    security_withdrawals = SecurityWithdrawal.objects.filter(common_filter)
    security_deposits = SecurityDeposit.objects.filter(common_filter)
    settlements = OptionSettlement.objects.filter(common_filter)
    actions = sorted(
        chain(buys, sales, security_withdrawals, security_deposits, settlements),
        key=attrgetter('datetime'),
    )
    return actions

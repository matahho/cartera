from django.db import transaction

from actions.models import BaseAction, ActionTypeChoice
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.models import PortfolioStatistics


def populate_average_capital(portfolio):
    cash_flow_actions = list(
        BaseAction.objects.filter(
            portfolio=portfolio,
            action_type__in=[
                ActionTypeChoice.WITHDRAWAL,
                ActionTypeChoice.DEPOSIT,
                ActionTypeChoice.SECURITY_WITHDRAWAL,
                ActionTypeChoice.SECURITY_DEPOSIT,
                ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
            ],
        ).select_related(
            'withdrawal',
            'deposit',
            'securitywithdrawal',
            'securitywithdrawal__security',
            'securitydeposit',
            'securitydeposit__security',
            'checkoutandwithdrawal',
            'checkoutandwithdrawal__receivable',
        )
    )
    all_cash_flow_actions = list(cash_flow_actions)
    start_date = (
        PortfolioStatistics.objects.filter(portfolio=portfolio)
        .order_by('date')
        .first()
        .date
    )
    stats = PortfolioStatistics.objects.filter(portfolio=portfolio)
    for item in stats:
        target_dt = get_timezone_adjusted_max_datetime_of_a_date(item.date)
        weighted_total_capital = 0
        total_days = (target_dt.date() - start_date).days + 1
        for action in all_cash_flow_actions:
            if action.datetime <= target_dt:
                weighted_total_capital += (
                    action.get_subclass_related_instance().get_net_cash_flow()
                    * ((target_dt.date() - action.datetime.date()).days + 1)
                )
        item.average_capital = round(weighted_total_capital / total_days)

    with transaction.atomic():
        PortfolioStatistics.objects.bulk_update(
            stats, ['average_capital', 'modified'], batch_size=5000
        )

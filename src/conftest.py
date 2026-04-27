from snapshottest.module import SnapshotModule

pytest_plugins = [
    'portfolios.tests.fixtures',
    'securities.tests.fixtures',
    'actions.tests.fixtures',
    'accounts.tests.fixtures',
    'actions.sales.tests.fixtures',
    'actions.buys.tests.fixtures',
    'receivables.tests.fixtures',
    'actions.dps.tests.fixtures',
    'actions.dps.tests.fixtures',
    'actions.deposits.tests.fixtures',
    'actions.withdrawals.tests.fixtures',
    'actions.investment_yields.tests.fixtures',
    'actions.capital_raise.tests.fixtures',
    'actions.option_settlements.tests.fixtures',
    'actions.denied_stock_right_usages.tests.fixtures',
    'actions.stock_right_usages.tests.fixtures',
    'actions.financial_costs.tests.fixtures',
    'actions.security_withdrawals.tests.fixtures',
    'actions.checkouts.tests.fixtures',
    'actions.portfolio_manager_commissions.tests.fixtures',
    'actions.security_deposits.tests.fixtures',
    'actions.stock_right_dismissals.tests.fixtures',
    'actions.underwrites.tests.fixtures',
    'actions.receivable_transfers.tests.fixtures',
    'actions.income.tests.fixtures',
    'actions.cost_amendments.tests.fixtures',
    'action_importers.ddn.tests.fixtures',
    'action_importers.dara.tests.fixtures',
    'action_importers.brokers_importers.tests.fixtures',
    'brokers.tests.fixtures.broker_fixtures',
    'notifications.tests.fixtures',
    'commissions.tests.fixtures',
    'xtra.tests.fixtures',
]


def pytest_sessionfinish(session, exitstatus):
    """Make the CI fail when there are some created or deprecated snapshots"""
    count_new_snapshots, _ = SnapshotModule.stats_new_snapshots()
    count_unvisited_snapshots, _ = SnapshotModule.stats_unvisited_snapshots()

    if count_new_snapshots or count_unvisited_snapshots:
        session.exitstatus = 1

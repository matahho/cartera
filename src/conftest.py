from snapshottest.module import SnapshotModule

pytest_plugins = [
    'portfolios.tests.fixtures.portfolio_fixtures',
    'securities.tests.fixtures.security_fixtures',
    'actions.tests.fixtures.action_fixtures',
    'accounts.tests.fixtures.user_fixtures',
    'accounts.tests.fixtures.api_client_fixtures',
    'actions.sales.tests.fixtures.sale',
    'actions.buys.tests.fixtures.buy',
    'accounts.tests.fixtures.all_actions',
    'accounts.tests.fixtures.statistics',
    'receivables.tests.fixtures',
    'actions.dps.tests.fixtures',
    'actions.dps.tests.fixtures',
    'actions.deposits.tests.fixtures.deposit',
    'actions.withdrawals.tests.fixtures.withdrawal',
    'actions.investment_yields.tests.fixtures.yield',
    'actions.buys.tests.fixtures.buy',
    'actions.capital_raise.tests.fixtures',
    'actions.option_settlements.tests.fixtures',
    'actions.stock_right_usages.tests.fixtures',
    'actions.financial_costs.tests.fixtures',
    'actions.security_withdrawals.tests.fixtures',
    'actions.checkouts.tests.fixtures',
    'actions.portfolio_manager_commissions.tests.fixtures',
    'actions.security_deposits.tests.fixtures',
    'actions.stock_right_dismissals.tests.fixtures',
    'action_importers.ddn.tests.fixtures',
    'notifications.tests.fixtures',
]


def pytest_sessionfinish(session, exitstatus):
    """Make the CI fail when there are some created or deprecated snapshots"""
    count_new_snapshots, _ = SnapshotModule.stats_new_snapshots()
    count_unvisited_snapshots, _ = SnapshotModule.stats_unvisited_snapshots()

    if count_new_snapshots or count_unvisited_snapshots:
        session.exitstatus = 1

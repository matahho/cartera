# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestActionExcelExporter.test_portfolioWithSomeActionsExists_tryToExportActionsIntoExcel_excelExportedCorrectly 1'
] = [
    {'action_type': 'receivable_transfer'},
    {'datetime': '2023-11-06T13:00:00Z'},
    {
        'description': 'Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security'
    },
    {'balance_change': 0},
    {'remaining_balance': -199984100},
    {'action_type': 'income'},
    {'datetime': '2023-10-11T12:40:00Z'},
    {'description': 'Earned 1,000 Rials as income.'},
    {'balance_change': 1000},
    {'remaining_balance': -199984100},
    {'action_type': 'underwrite_conversion'},
    {'datetime': '2023-10-11T12:35:00Z'},
    {
        'description': 'Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).'
    },
    {'balance_change': 0},
    {'remaining_balance': -199985100},
    {'action_type': 'option_settlement'},
    {'datetime': '2023-10-10T13:00:00Z'},
    {
        'description': 'Balance change of  -200,000,000 Rials, -330 change in number of putin-stock (طunluck) option contracts and 200,000 change in number of foo (bar)'
    },
    {'balance_change': -200000000},
    {'remaining_balance': -199985100},
    {'action_type': 'investment_yield'},
    {'datetime': '2023-10-04T12:00:00Z'},
    {'description': 'Earned 10,000 Rials as yield of fund_sec (fund1) security .'},
    {'balance_change': 10000},
    {'remaining_balance': 14900},
    {'action_type': 'security_withdrawal'},
    {'datetime': '2023-01-11T14:00:00Z'},
    {
        'description': 'Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio'
    },
    {'balance_change': 0},
    {'remaining_balance': 4900},
    {'action_type': 'security_deposit'},
    {'datetime': '2023-01-10T14:00:00Z'},
    {
        'description': 'Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio'
    },
    {'balance_change': 0},
    {'remaining_balance': 4900},
    {'action_type': 'stock_right_dismissal'},
    {'datetime': '2023-01-09T14:00:00Z'},
    {
        'description': 'Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities'
    },
    {'balance_change': 0},
    {'remaining_balance': 4900},
    {'action_type': 'denied_stock_right_usage'},
    {'datetime': '2023-01-08T14:00:00Z'},
    {'description': 'Change 3 number of stock right of foo (bar) to foo (bar)'},
    {'balance_change': 0},
    {'remaining_balance': 4900},
    {'action_type': 'stock_right_usage'},
    {'datetime': '2023-01-08T14:00:00Z'},
    {
        'description': 'Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)'
    },
    {'balance_change': -3000},
    {'remaining_balance': 4900},
    {'action_type': 'checkout_and_withdrawal'},
    {'datetime': '2023-01-07T14:00:00Z'},
    {
        'description': 'Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security'
    },
    {'balance_change': 0},
    {'remaining_balance': 7900},
    {'action_type': 'checkout_and_deposit'},
    {'datetime': '2023-01-07T13:00:00Z'},
    {
        'description': 'Add 300 Rials to balance for receiving the receivable of foo (bar) security'
    },
    {'balance_change': 300},
    {'remaining_balance': 7900},
    {'action_type': 'dps'},
    {'datetime': '2023-01-06T13:00:00Z'},
    {
        'description': 'Earned 300 Rials from dividend profit of foo (bar) security for holding 15 of shares for a profit of 20 Rials per share.'
    },
    {'balance_change': 0},
    {'remaining_balance': 7600},
    {'action_type': 'capital_raise_registration'},
    {'datetime': '2023-01-06T12:00:00Z'},
    {
        'description': 'Total volume of 5 made tradable by registration of capital raise of security foo (bar)'
    },
    {'balance_change': 0},
    {'remaining_balance': 7600},
    {'action_type': 'financial_cost'},
    {'datetime': '2023-01-05T13:00:00Z'},
    {'description': 'Withdraw 50 Rials from portfolio as financial cost.'},
    {'balance_change': -50},
    {'remaining_balance': 7600},
    {'action_type': 'pm_commission'},
    {'datetime': '2023-01-05T12:00:00Z'},
    {
        'description': 'Withdraw 150 Rials from portfolio as portfolio manager commission.'
    },
    {'balance_change': -150},
    {'remaining_balance': 7650},
    {'action_type': 'capital_raise'},
    {'datetime': '2023-01-05T12:00:00Z'},
    {
        'description': 'Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares'
    },
    {'balance_change': 0},
    {'remaining_balance': 7800},
    {'action_type': 'sale'},
    {'datetime': '2023-01-04T12:00:00Z'},
    {
        'description': 'Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.'
    },
    {'balance_change': 900},
    {'remaining_balance': 7800},
    {'action_type': 'buy'},
    {'datetime': '2023-01-03T12:00:00Z'},
    {
        'description': 'Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.'
    },
    {'balance_change': -2000},
    {'remaining_balance': 6900},
    {'action_type': 'withdrawal'},
    {'datetime': '2023-01-02T12:00:00Z'},
    {'description': 'Withdraw 1,100 Rials.'},
    {'balance_change': -1100},
    {'remaining_balance': 8900},
    {'action_type': 'deposit'},
    {'datetime': '2023-01-01T12:00:00Z'},
    {'description': 'Deposited 10,000 Rials.'},
    {'balance_change': 10000},
    {'remaining_balance': 10000},
]

snapshots[
    'TestActionExcelExporter.test_portfolioWithoutAnyActions_tryToExportActionsIntoExcel_emptyExcelEportedCorrectly 1'
] = []

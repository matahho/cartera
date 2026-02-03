# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestActionTypeList.test_thereAreSomeActions_actionTypeListAPICalled_responseReturnedAllActions 1'
] = {
    'buy': 'Buy',
    'capital_raise': 'Capital Raise',
    'capital_raise_registration': 'Capital Raise Registration',
    'checkout_and_deposit': 'Checkout and Deposit',
    'checkout_and_withdrawal': 'Checkout and Withdrawal',
    'cost_amendment': 'Cost Amendment',
    'denied_stock_right_usage': 'Denied Stock Right Usage',
    'deposit': 'Deposit',
    'dps': 'Dividend Per Share',
    'financial_cost': 'Financial Cost',
    'income': 'Income',
    'investment_yield': 'Investment Yield',
    'option_settlement': 'Option Settlement',
    'pm_commission': 'Portfolio Manager Commission',
    'receivable_transfer': 'Receivable Transfer',
    'sale': 'Sale',
    'security_deposit': 'Security Deposit',
    'security_withdrawal': 'Security Withdrawal',
    'stock_right_dismissal': 'Stock Right Dismissal',
    'stock_right_usage': 'Stock Right Usage',
    'underwrite_conversion': 'Underwrite Conversion',
    'withdrawal': 'Withdrawal',
}

snapshots[
    'TestActionTypeList.test_unAuthUserExists_actionTypeListAPICalled_errorReturned 1'
] = {'detail': 'Authentication credentials were not provided.'}

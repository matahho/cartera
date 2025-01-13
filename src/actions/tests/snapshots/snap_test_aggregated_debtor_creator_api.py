# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestAggregatedDebtorCreatorAPI.test_portfolioWithDepositeExists_debtorCreatorAPICalled_returnCorrectResponse 1'
] = b'{"debtor":0,"creditor":10000.0,"remaining_balance":10000.0}'

snapshots[
    'TestAggregatedDebtorCreatorAPI.test_portfolioWithWithdrawAndDepositeActionsExists_debtorCreditorAPICalled_returnCorrectResponse 1'
] = b'{"debtor":-200000.0,"creditor":200000.0,"remaining_balance":0}'

snapshots[
    'TestAggregatedDebtorCreatorAPI.test_portfolioWithWithdrawExists_debtorCreditorAPICalled_returnCorrectResponse 1'
] = b'{"debtor":-616109500.0,"creditor":0,"remaining_balance":-616109500.0}'

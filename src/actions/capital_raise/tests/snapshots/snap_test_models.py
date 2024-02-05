# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidAccumulatedProfitDataCreated_errorReturned 1'
] = "{'__all__': ['Constraint “positive_capital_raise_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidCapitalBeforeRaiseCreated_errorReturned 1'
] = "{'__all__': ['Constraint “capital_before_raise_not_zero_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidMarketCapBeforeRaiseCreated_errorReturned 1'
] = "{'__all__': ['Constraint “market_cap_before_raise_not_zero_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidOutsiderEquityDataCreated_errorReturned 1'
] = "{'__all__': ['Constraint “positive_capital_raise_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidRetainedEarningsDataCreated_errorReturned 1'
] = "{'__all__': ['Constraint “positive_capital_raise_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithInvalidSharePremiumDataCreated_errorReturned 1'
] = "{'__all__': ['Constraint “positive_capital_raise_constraint” is violated.']}"

snapshots[
    'TestCapitalRaiseModel.test_userOwnASecurity_capitalRaiseWithOusiderEquityAndWithoutStockRightSecurityCreated_errorReturned 1'
] = "{'__all__': ['Constraint “stock_right_not_none_constraint” is violated.']}"

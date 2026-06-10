"""
Django Ledger created by Miguel Sanda <msanda@arrobalytics.com>.
Copyright© EDMA Group Inc licensed under the GPLv3 Agreement.

This is the base Chart of Accounts that has all the possible accounts that are useful for the preparation of the
Financial Statements. A user may choose to use the default CoA at the creation of each EntityModel but it is not
required. The default CoA is intended to provide a QuickStart solution for most use cases.

The Chart of Accounts is broadly bifurcated into 5 different Sections:
    1. Assets:
    2. Liabilities
    3. Shareholder's Equity
    4. Income
    5. Expenses
    8. COGS


The Django Ledger Default Chart of Accounts must include the following fields:
    * Code - String
    * Role - A choice from any of the possible account roles (see django_ledger.roles module).
    * Balance Type - A CREDIT or DEBIT balance account setting.
    * Name - A human readable name.
    * Parent - The parent account of the AccountModel instance.

"""

from itertools import groupby
from typing import Dict, List

from django.utils.translation import gettext_lazy as _

from accounting.exceptions import DjangoLedgerConfigurationError
from accounting.io import (
    roles,
    ROOT_ASSETS,
    ROOT_INCOME,
    ROOT_EXPENSES,
    ROOT_LIABILITIES,
    ROOT_CAPITAL,
    ROOT_COGS,
)
from accounting.settings import DJANGO_LEDGER_DEFAULT_COA

DEFAULT_CHART_OF_ACCOUNTS = [
    # ---------# ASSETS START #---------#
    # CURRENT ASSETS  ------
    {
        'code': '1110',
        'role': roles.ASSET_CA_CASH,
        'balance_type': 'debit',
        'name': _('Short Term Banks'),
        'parent': None,
    },
    {
        'code': '1120',
        'role': roles.ASSET_CA_CASH,
        'balance_type': 'debit',
        'name': _('Long Term Banks'),
        'parent': None,
    },
    {
        'code': '1210',
        'role': roles.ASSET_CA_RECEIVABLES,
        'balance_type': 'debit',
        'name': _('Bank Receivables'),
        'parent': None,
    },
    {
        'code': '1220',
        'role': roles.ASSET_CA_RECEIVABLES,
        'balance_type': 'debit',
        'name': _('Stock Receivables'),
        'parent': None,
    },
    {
        'code': '1230',
        'role': roles.ASSET_CA_RECEIVABLES,
        'balance_type': 'debit',
        'name': _('Fixed Income Receivables'),
        'parent': None,
    },
    {
        'code': '1310',
        'role': roles.ASSET_CA_CASH,
        'balance_type': 'debit',
        'name': _('Current Brokers Balances'),
        'parent': None,
    },
    # LONG TERM INVESTMENTS ------
    {
        'code': '1410',
        'role': roles.ASSET_CA_RECEIVABLES,
        'balance_type': 'debit',
        'name': _('Other Receivables'),
        'parent': None,
    },
    {
        'code': '1420',
        'role': roles.ASSET_CA_RECEIVABLES,
        'balance_type': 'debit',
        'name': _('Fund Receivables'),
        'parent': None,
    },
    {
        'code': '1510',
        'role': roles.ASSET_CA_MKT_SECURITIES,
        'balance_type': 'debit',
        'name': _('Bourse Securities'),
        'parent': None,
    },
    {
        'code': '1511',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('Bourse Security Valuations'),
        'parent': None,
    },
    {
        'code': '1520',
        'role': roles.ASSET_CA_MKT_SECURITIES,
        'balance_type': 'debit',
        'name': _('Fara Bourse Securities'),
        'parent': None,
    },
    {
        'code': '1521',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('Fara Bourse Security Valuations'),
        'parent': None,
    },
    {
        'code': '1530',
        'role': roles.ASSET_CA_MKT_SECURITIES,
        'balance_type': 'debit',
        'name': _('ETFs'),
        'parent': None,
    },
    {
        'code': '1531',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('ETF Valuations'),
        'parent': None,
    },
    {
        'code': '1540',
        'role': roles.ASSET_CA_MKT_SECURITIES,
        'balance_type': 'debit',
        'name': _('Fixed Income Securities'),
        'parent': None,
    },
    {
        'code': '1541',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('Fixed Income Security Valuations'),
        'parent': None,
    },
    {
        'code': '1550',
        'role': roles.ASSET_CA_INVENTORY,
        'balance_type': 'debit',
        'name': _('non-Exchange Funds'),
        'parent': None,
    },
    {
        'code': '1551',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('non-Exchange Fund Valuations'),
        'parent': None,
    },
    {
        'code': '1560',
        'role': roles.ASSET_CA_MKT_SECURITIES,
        'balance_type': 'debit',
        'name': _('Options'),
        'parent': None,
    },
    {
        'code': '1561',
        'role': roles.ASSET_ADJUSTMENTS,
        'balance_type': 'debit',
        'name': _('Option Valuations'),
        'parent': None,
    },
    {
        'code': '1999',
        'role': roles.ASSET_CA_PREPAID,
        'balance_type': 'debit',
        'name': _('Cash Prepaid'),
        'parent': None,
    },
    # ---------# ASSETS END #---------#
    # ---------# LIABILITIES START #---------#
    # CURRENT LIABILITIES ------
    {
        'code': '2410',
        'role': roles.LIABILITY_CL_WAGES_PAYABLE,
        'balance_type': 'credit',
        'name': _('Portfolio Manager Fees'),
        'parent': None,
    },
    {
        'code': '2510',
        'role': roles.LIABILITY_CL_DEFERRED_REVENUE,
        'balance_type': 'credit',
        'name': _('Bank Receivable Discounts'),
        'parent': None,
    },
    {
        'code': '2520',
        'role': roles.LIABILITY_CL_INTEREST_PAYABLE,
        'balance_type': 'credit',
        'name': _('Stock Receivable Discounts'),
        'parent': None,
    },
    {
        'code': '2530',
        'role': roles.LIABILITY_CL_ACC_PAYABLE,
        'balance_type': 'credit',
        'name': _('Commission Adjustment'),
        'parent': None,
    },
    {
        'code': '2560',
        'role': roles.LIABILITY_CL_OTHER,
        'balance_type': 'credit',
        'name': _('Other Liabilities'),
        'parent': None,
    },
    {
        'code': '2610',
        'role': roles.LIABILITY_CL_CREDIT_LINE,
        'balance_type': 'credit',
        'name': _('Credit Lines'),
        'parent': None,
    },
    # ---------# LIABILITIES END #---------#
    # ---------# SHEREHOLDERS EQUITY START #---------#
    # CAPITAL ACCOUNTS ------
    {
        'code': '3110',
        'role': roles.EQUITY_CAPITAL,
        'balance_type': 'credit',
        'name': _('Investor Deposit'),
        'parent': None,
    },
    {
        'code': '3120',
        'role': roles.EQUITY_CAPITAL,
        'balance_type': 'credit',
        'name': _('Commission Deposit'),
        'parent': None,
    },
    {
        'code': '3130',
        'role': roles.EQUITY_CAPITAL,
        'balance_type': 'credit',
        'name': _('Investor Withdrawal'),
        'parent': None,
    },
    {
        'code': '3140',
        'role': roles.EQUITY_ADJUSTMENT,
        'balance_type': 'credit',
        'name': _('Performance Account'),
        'parent': None,
    },
    # REVENUE ACCOUNTS ------
    {
        'code': '4110',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('Stock and Stock Right Sale'),
        'parent': None,
    },
    {
        'code': '4120',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('Security Sale'),
        'parent': None,
    },
    {
        'code': '4130',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('ETF Sale'),
        'parent': None,
    },
    {
        'code': '4140',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('non-ETF Funds Sale'),
        'parent': None,
    },
    {
        'code': '4150',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('Option Position Close'),
        'parent': None,
    },
    {
        'code': '4160',
        'role': roles.INCOME_OPERATIONAL,
        'balance_type': 'credit',
        'name': _('Option Settlement Income'),
        'parent': None,
    },
    {
        'code': '4210',
        'role': roles.INCOME_PASSIVE,
        'balance_type': 'credit',
        'name': _('Bank Dividend Income'),
        'parent': None,
    },
    {
        'code': '4220',
        'role': roles.INCOME_PASSIVE,
        'balance_type': 'credit',
        'name': _('Security Dividend Income'),
        'parent': None,
    },
    {
        'code': '4230',
        'role': roles.INCOME_PASSIVE,
        'balance_type': 'credit',
        'name': _('Fixed Income Securities Income'),
        'parent': None,
    },
    {
        'code': '4240',
        'role': roles.INCOME_PASSIVE,
        'balance_type': 'credit',
        'name': _('Fund dividends'),
        'parent': None,
    },
    {
        'code': '4410',
        'role': roles.INCOME_CAPITAL_GAIN_LOSS,
        'balance_type': 'credit',
        'name': _('Stock and Stock Right Valuation'),
        'parent': None,
    },
    {
        'code': '4420',
        'role': roles.INCOME_CAPITAL_GAIN_LOSS,
        'balance_type': 'credit',
        'name': _('Fixed Income Security Valuation'),
        'parent': None,
    },
    {
        'code': '4430',
        'role': roles.INCOME_CAPITAL_GAIN_LOSS,
        'balance_type': 'credit',
        'name': _('ETF Funds Valuation'),
        'parent': None,
    },
    {
        'code': '4440',
        'role': roles.INCOME_CAPITAL_GAIN_LOSS,
        'balance_type': 'credit',
        'name': _('non-ETF Funds Valuation'),
        'parent': None,
    },
    {
        'code': '4910',
        'role': roles.INCOME_OTHER,
        'balance_type': 'credit',
        'name': _('Other Incomes'),
        'parent': None,
    },
    # EXPENSE ACCOUNTS ------
    {
        'code': '5110',
        'role': roles.EXPENSE_OPERATIONAL,
        'balance_type': 'debit',
        'name': _('Security Sale Commission'),
        'parent': None,
    },
    {
        'code': '5210',
        'role': roles.EXPENSE_OPERATIONAL,
        'balance_type': 'debit',
        'name': _('Portfolio Manager Fix Commission'),
        'parent': None,
    },
    {
        'code': '5220',
        'role': roles.EXPENSE_OPERATIONAL,
        'balance_type': 'debit',
        'name': _('Portfolio Manager Dynamic Commission'),
        'parent': None,
    },
    {
        'code': '5310',
        'role': roles.EXPENSE_TAXES,
        'balance_type': 'debit',
        'name': _('Security Sale Tax'),
        'parent': None,
    },
    {
        'code': '5410',
        'role': roles.EXPENSE_DEPRECIATION,
        'balance_type': 'debit',
        'name': _('Bank Interest Depreciation'),
        'parent': None,
    },
    {
        'code': '5420',
        'role': roles.EXPENSE_DEPRECIATION,
        'balance_type': 'debit',
        'name': _('Security Dividend Depreciation'),
        'parent': None,
    },
    {
        'code': '5430',
        'role': roles.EXPENSE_OPERATIONAL,
        'balance_type': 'debit',
        'name': _('Bank Commission'),
        'parent': None,
    },
    {
        'code': '5440',
        'role': roles.EXPENSE_INTEREST_ST,
        'balance_type': 'debit',
        'name': _('Bank Cost of Borrow'),
        'parent': None,
    },
    {
        'code': '5450',
        'role': roles.EXPENSE_OTHER,
        'balance_type': 'debit',
        'name': _('Other Expenses'),
        'parent': None,
    },
    # COGS ACCOUNTS ------
    {
        'code': '8010',
        'role': roles.COGS,
        'balance_type': 'debit',
        'name': _('COGS'),
        'parent': None,
    },
]


def get_default_coa() -> List[Dict]:
    if DJANGO_LEDGER_DEFAULT_COA is not None and isinstance(
        DJANGO_LEDGER_DEFAULT_COA, list
    ):
        return DJANGO_LEDGER_DEFAULT_COA
    return DEFAULT_CHART_OF_ACCOUNTS


if DJANGO_LEDGER_DEFAULT_COA:
    DJANGO_LEDGER_DEFAULT_COA = get_default_coa()

PREFIX_MAP = {
    'in': ROOT_INCOME,
    'ex': ROOT_EXPENSES,
    'lia': ROOT_LIABILITIES,
    'eq': ROOT_CAPITAL,
    'asset': ROOT_ASSETS,
    'cogs': ROOT_COGS,
}

for i in DEFAULT_CHART_OF_ACCOUNTS:
    i['root_group'] = PREFIX_MAP[i['role'].split('_')[0]]

DEFAULT_CHART_OF_ACCOUNTS.sort(key=lambda x: (x['root_group'], x['role'], x['code']))
CHART_OF_ACCOUNTS_ROOT_MAP = {
    k: list(v)
    for k, v in groupby(DEFAULT_CHART_OF_ACCOUNTS, key=lambda x: x['root_group'])
}


def verify_unique_code():
    """
    A function that verifies that there are no duplicate code in the Default CoA during the development and launch.
    """
    code_list = [i['code'] for i in DEFAULT_CHART_OF_ACCOUNTS]
    code_set = set(code_list)
    if not len(code_list) == len(code_set):
        raise DjangoLedgerConfigurationError('Default CoA is not unique.')


verify_unique_code()

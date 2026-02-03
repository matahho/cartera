from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.financial_costs.models import FinancialCost
from actions.investment_yields.models import InvestmentYield
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from actions.visitors.base_visitor import BaseVisitor
from actions.withdrawals.models import Withdrawal
from actions.receivable_transfers.models import ReceivableTransfer


class ReceivableActionVisitor(BaseVisitor):
    def __init__(self):
        self.share_count = None
        self.amount_per_share = None

    def visit_buy(self, buy: Buy):
        pass

    def visit_sale(self, sale: Sale):
        pass

    def visit_deposit(self, deposit: Deposit):
        pass

    def visit_withdrawal(self, withdrawal: Withdrawal):
        pass

    def visit_capital_raise(self, capital_raise: CapitalRaise):
        pass

    def visit_portfolio_manager_commission(
        self, pm_commission: PortfolioManagerCommission
    ):
        pass

    def visit_financial_cost(self, financial_cost: FinancialCost):
        pass

    def visit_dps(self, dps: DPS):
        self.share_count, self.amount_per_share = (
            dps.share_count,
            dps.dividend_per_share,
        )

    def visit_receivable_transfer(self, receivable_transfer: ReceivableTransfer):
        self.share_count = receivable_transfer.total_receivable_volume

        if receivable_transfer.total_receivable_volume == 0:
            self.amount_per_share = None

        else:
            self.amount_per_share = (
                receivable_transfer.total_receivable_amount
                / receivable_transfer.total_receivable_volume
            )

    def visit_checkout_and_withdrawal(
        self, checkout_and_withdrawal: CheckoutAndWithdrawal
    ):
        pass

    def visit_checkout_and_deposit(self, checkout_and_deposit: CheckoutAndDeposit):
        pass

    def visit_stock_right_usage(self, usage: StockRightUsage):
        pass

    def visit_denied_stock_right_usage(self, denied: DeniedStockRightUsage):
        pass

    def visit_stock_right_dismissal(self, stock_right_dismissal: StockRightDismissal):
        self.share_count = stock_right_dismissal.dismissed_volume
        if stock_right_dismissal.total_receivable_amount:
            self.amount_per_share = (
                stock_right_dismissal.total_receivable_amount
                / stock_right_dismissal.dismissed_volume
            )

    def visit_security_deposit(self, security_deposit: SecurityDeposit):
        pass

    def visit_security_withdrawal(self, security_withdrawal: SecurityWithdrawal):
        pass

    def visit_capital_raise_registration(
        self, capital_raise_registration: CapitalRaiseRegistration
    ):
        pass

    def visit_investment_yield(self, investment_yield: InvestmentYield):
        pass

    def visit_option_settlement(self, option_settlement):
        pass

    def visit_underwrite_conversion(self, underwrite):
        pass

    def visit_income(self, income):
        pass

    def visit_cost_amendment(self, cost_amendment):
        pass

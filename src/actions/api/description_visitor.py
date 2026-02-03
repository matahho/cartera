from django.utils.translation import gettext_lazy as _
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.cost_amendments.models import CostAmendment
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.financial_costs.models import FinancialCost
from actions.income.models import Income
from actions.investment_yields.models import InvestmentYield
from actions.option_settlements.models import OptionSettlement
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from actions.visitors.base_visitor import BaseVisitor
from actions.withdrawals.models import Withdrawal
from actions.receivable_transfers.models import ReceivableTransfer


class DescriptionActionVisitor(BaseVisitor):
    def visit_buy(self, buy: Buy):
        return _(
            'Buy {volume} number of {security_name} security for a price of {price} Rials per share '
            'for a total of {total_value} Rials.'
        ).format(
            volume='{:,}'.format(int(buy.volume)),
            security_name=str(buy.security),
            price='{:,}'.format(int(buy.inoperative_price)),
            total_value='{:,}'.format(int(buy.total_value)),
        )

    def visit_sale(self, sale: Sale):
        return _(
            'Sold {volume} number of {security_name} security for a price of {price} Rials per share'
            ' for a total of {total_value} Rials.'
        ).format(
            volume='{:,}'.format(int(sale.volume)),
            security_name=str(sale.security),
            price='{:,}'.format(int(sale.inoperative_price)),
            total_value='{:,}'.format(int(sale.total_value)),
        )

    def visit_deposit(self, deposit: Deposit):
        return _('Deposited {amount} Rials.').format(
            amount='{:,}'.format(
                int(deposit.issued_units * deposit.issuance_nav_per_unit)
            )
        )

    def visit_withdrawal(self, withdrawal: Withdrawal):
        return _('Withdraw {amount} Rials.').format(
            amount='{:,}'.format(
                int(withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit)
            )
        )

    def visit_capital_raise(self, capital_raise: CapitalRaise):
        if (
            capital_raise.get_issued_stocks_right_volume() == 0
            and capital_raise.get_issued_bonus_share_volume() == 0
        ):
            return _(
                'Capital raise of security {name} but in this capital raise no bonus'
                ' share or stock right issued due to having less than minimum threshold share count'
            ).format(name=str(capital_raise.security))
        stock_right_description = (
            _('{volume} number of {name} as stock right security').format(
                volume='{:,}'.format(
                    int(capital_raise.get_issued_stocks_right_volume())
                ),
                name=str(capital_raise.stock_right_security),
            )
            if capital_raise.get_issued_stocks_right_volume() > 0
            else ''
        )
        bonus_share_description = (
            _('{volume} number of {name} as bonus shares').format(
                volume='{:,}'.format(
                    int(capital_raise.get_issued_bonus_share_volume())
                ),
                name=str(capital_raise.security),
            )
            if capital_raise.get_issued_bonus_share_volume() > 0
            else ''
        )
        description = []
        if stock_right_description:
            description.append(stock_right_description)
        if bonus_share_description:
            description.append(bonus_share_description)
        return _('Earned ') + _(' and ').join(description)

    def visit_portfolio_manager_commission(
        self, pm_commission: PortfolioManagerCommission
    ):
        return (
            _('Withdraw {amount} Rials from portfolio for {description}.').format(
                amount='{:,}'.format(int(pm_commission.amount)),
                description=pm_commission.portfolio_manager_description,
            )
            if pm_commission.portfolio_manager_description
            else _(
                'Withdraw {amount} Rials from portfolio as portfolio manager commission.'
            ).format(amount='{:,}'.format(int(pm_commission.amount)))
        )

    def visit_financial_cost(self, f_cost: FinancialCost):
        return _('Withdraw {amount} Rials from portfolio as financial cost.').format(
            amount='{:,}'.format(int(f_cost.amount))
        )

    def visit_dps(self, dps: DPS):
        return _(
            'Earned {total} Rials from dividend profit of {name} security for holding {share_count} of shares for a '
            'profit of {dividend} Rials per share.'
        ).format(
            total='{:,}'.format(int(dps.get_total_amount())),
            name=str(dps.security),
            share_count='{:,}'.format(dps.share_count),
            dividend='{:,}'.format(int(dps.dividend_per_share)),
        )

    def visit_checkout_and_withdrawal(self, c_and_withdraw: CheckoutAndWithdrawal):
        return _(
            'Withdraw {amount} Rials for withdrawal of receivables of {name} security'
        ).format(
            name=str(c_and_withdraw.get_security()),
            amount='{:,}'.format(int(c_and_withdraw.get_amount())),
        )

    def visit_checkout_and_deposit(self, c_and_deposit: CheckoutAndDeposit):
        return _(
            'Add {amount} Rials to balance for receiving the receivable of {name} security'
        ).format(
            amount='{:,}'.format(int(c_and_deposit.get_amount())),
            name=str(c_and_deposit.get_security()),
        )

    def visit_stock_right_usage(self, usage: StockRightUsage):
        return _(
            'Change {volume} number of stock right of {original_name} to'
            ' {original_name} for a total value of {amount} Rials'
            ' by using the stock securities of security {original_name}'
        ).format(
            volume='{:,}'.format(int(usage.used_volume)),
            original_name=str(usage.original_security),
            amount='{:,}'.format(int(abs(usage.get_balance_change_amount()))),
        )

    def visit_denied_stock_right_usage(self, denied: StockRightUsage):
        return _(
            'Change {volume} number of stock right of {original_name} to'
            ' {original_name}'
        ).format(
            volume='{:,}'.format(int(denied.used_volume)),
            original_name=str(denied.original_security),
        )

    def visit_stock_right_dismissal(self, dismissal: StockRightDismissal):
        return _(
            'Earned {amount} Rials as receivables and '
            'lost {volume} number of {name} for dismissal of'
            ' stock right securities'
        ).format(
            amount='{:,}'.format(int(dismissal.total_receivable_amount)),
            volume='{:,}'.format(int(dismissal.dismissed_volume)),
            name=str(dismissal.stock_right_security),
        )

    def visit_security_deposit(self, security_deposit: SecurityDeposit):
        return _(
            'Transferred {volume} numbers of {security} for a total value of {total_value} into portfolio'
        ).format(
            volume='{:,}'.format(int(security_deposit.deposit_volume)),
            security=str(security_deposit.security),
            total_value='{:,}'.format(
                int(security_deposit.deposit_volume * security_deposit.deposit_price)
            ),
        )

    def visit_security_withdrawal(self, security_withdrawal: SecurityWithdrawal):
        return _(
            'Transferred {volume} numbers of {security} for a total value of {total_value} out of portfolio'
        ).format(
            volume='{:,}'.format(int(security_withdrawal.withdrawal_volume)),
            security=str(security_withdrawal.security),
            total_value='{:,}'.format(
                int(
                    security_withdrawal.withdrawal_volume
                    * security_withdrawal.withdrawal_price
                )
            ),
        )

    def visit_capital_raise_registration(
        self, capital_raise_registration: CapitalRaiseRegistration
    ):
        return _(
            'Total volume of {share_count} made tradable by registration of capital raise of security {security}'
        ).format(
            share_count='{:,}'.format(
                int(capital_raise_registration.registered_bonus_shares_count)
            ),
            security=str(capital_raise_registration.security),
        )

    def visit_investment_yield(self, investment_yield: InvestmentYield):
        return _(
            'Earned {total_value} Rials as yield of {yield_name} security .'
        ).format(
            total_value='{:,}'.format(int(investment_yield.total_value)),
            yield_name=investment_yield.security,
        )

    def visit_option_settlement(self, option_settlement: OptionSettlement):
        return _(
            'Balance change of  {total_value} Rials, {option_change} change in number of {option_security_name} option'
            ' contracts and {underlying_asset_change} change in number of {underlying_asset_security_name}'
        ).format(
            total_value='{:,}'.format(
                int(option_settlement.get_total_balance_change())
            ),
            option_change='{:,}'.format(option_settlement.get_option_volume_change()),
            option_security_name=str(option_settlement.security),
            underlying_asset_change='{:,}'.format(
                option_settlement.get_underlying_asset_change()
            ),
            underlying_asset_security_name=str(option_settlement.underlying_asset),
        )

    def visit_underwrite_conversion(self, underwrite_conversion: UnderwriteConversion):
        return _(
            'Earned {volume} number of {underlying_asset_name} security for underwrite of {underwrite_security_name}.'
        ).format(
            volume='{:,}'.format(underwrite_conversion.volume),
            underwrite_security_name=str(underwrite_conversion.underwrite_security),
            underlying_asset_name=str(underwrite_conversion.underlying_asset),
        )

    def visit_income(self, income: Income):
        return (
            _(
                'Earned {amount} Rials as income for {portfolio_manager_description}.'
            ).format(
                amount='{:,}'.format(int(income.amount)),
                portfolio_manager_description=income.portfolio_manager_description,
            )
            if income.portfolio_manager_description
            else _('Earned {amount} Rials as income.').format(
                amount='{:,}'.format(int(income.amount))
            )
        )

    def visit_receivable_transfer(self, receivable_transfer: ReceivableTransfer):
        return _(
            'Added receivable with total value of {total_amount} Rials and total volume of {total_volume} for the'
            ' {security_name} security'
        ).format(
            total_amount='{:,}'.format(int(receivable_transfer.get_total_amount())),
            security_name='{}'.format(receivable_transfer.security),
            total_volume='{:,}'.format(receivable_transfer.total_receivable_volume),
        )

    def visit_cost_amendment(self, cost_amendment: CostAmendment):
        return _(
            'Cost Amendment for {security_name} security '
            'for a total of {change_amount} Rials and balance changed of {balance_change_amount} Rials'
        ).format(
            security_name=str(cost_amendment.security),
            change_amount='{:,}'.format(int(cost_amendment.change_amount)),
            balance_change_amount='{:,}'.format(int(-cost_amendment.change_amount)),
        )

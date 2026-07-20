from actions.visitors.base_visitor import BaseVisitor
from brokers.repository import BrokerRepository
from securities.reports.brokers_assets import BrokerAssets, SecurityPerBrokerEntry


class BrokerAssetActionVisitor(BaseVisitor):
    def __init__(self, target_datetime):
        self.target_datetime = target_datetime
        self._broker_asset_map = {}
        self.broker_repository = BrokerRepository()

    def visit_deposit(self, deposit):
        self._change_remaining_balance(deposit.broker_id, deposit.get_net_cash_flow())

    def visit_withdrawal(self, withdrawal):
        self._change_remaining_balance(
            withdrawal.broker_id, withdrawal.get_net_cash_flow()
        )

    def visit_buy(self, buy):
        self._change_remaining_balance(buy.broker_id, buy.total_value * -1)
        self._change_security_volume(
            security=buy.security,
            broker_id=buy.broker_id,
            volume_change=buy.volume,
            tradable_volume_change=buy.volume,
        )

    def visit_sale(self, sale):
        self._change_remaining_balance(sale.broker_id, sale.total_value)
        self._change_security_volume(
            security=sale.security,
            broker_id=sale.broker_id,
            volume_change=sale.volume * -1,
            tradable_volume_change=sale.volume * -1,
        )

    def visit_security_deposit(self, security_deposit):
        self._change_security_volume(
            security=security_deposit.security,
            broker_id=security_deposit.broker_id,
            volume_change=security_deposit.deposit_volume,
            tradable_volume_change=(
                security_deposit.deposit_volume if security_deposit.is_tradable else 0
            ),
            non_tradable_volume_change=(
                0 if security_deposit.is_tradable else security_deposit.deposit_volume
            ),
        )

    def visit_security_withdrawal(self, security_withdrawal):
        self._change_security_volume(
            security=security_withdrawal.security,
            broker_id=security_withdrawal.broker_id,
            volume_change=security_withdrawal.withdrawal_volume * -1,
            tradable_volume_change=security_withdrawal.withdrawal_volume * -1,
        )

    def visit_capital_raise(self, capital_raise):
        stock_rights_by_broker = self._distribute_amount(
            volume=capital_raise.issued_stock_rights,
            security=capital_raise.security,
        )
        bonus_shares_by_broker = self._distribute_amount(
            volume=capital_raise.issued_bonus_shares,
            security=capital_raise.security,
        )

        for broker_id in stock_rights_by_broker | bonus_shares_by_broker:
            stock_rights = stock_rights_by_broker.get(broker_id, 0)
            bonus_shares = bonus_shares_by_broker.get(broker_id, 0)

            if stock_rights and capital_raise.stock_right_security_id:
                self._change_security_volume(
                    security=capital_raise.stock_right_security,
                    broker_id=broker_id,
                    volume_change=stock_rights,
                    tradable_volume_change=stock_rights,
                )
            if bonus_shares:
                self._change_security_volume(
                    security=capital_raise.security,
                    broker_id=broker_id,
                    volume_change=bonus_shares,
                    non_tradable_volume_change=bonus_shares,
                )

    def visit_capital_raise_registration(self, capital_raise_registration):
        registered_shares_by_broker = self._distribute_amount(
            volume=capital_raise_registration.registered_bonus_shares_count,
            security=capital_raise_registration.security,
        )

        for broker_id in registered_shares_by_broker:
            registered_shares = registered_shares_by_broker.get(broker_id, 0)
            self._change_security_volume(
                security=capital_raise_registration.security,
                broker_id=broker_id,
                volume_change=0,
                tradable_volume_change=registered_shares,
                non_tradable_volume_change=registered_shares * -1,
            )

    def visit_stock_right_usage(self, stock_right_usage):
        used_volume_by_broker = self._distribute_amount(
            volume=stock_right_usage.used_volume,
            security=stock_right_usage.stock_right_security,
        )

        for broker_id, used_volume in used_volume_by_broker.items():
            self._change_security_volume(
                security=stock_right_usage.stock_right_security,
                broker_id=broker_id,
                volume_change=used_volume * -1,
                tradable_volume_change=used_volume * -1,
            )
            self._change_security_volume(
                security=stock_right_usage.original_security,
                broker_id=broker_id,
                volume_change=used_volume,
                non_tradable_volume_change=used_volume,
            )

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        used_volume_by_broker = self._distribute_amount(
            volume=denied_stock_right_usage.used_volume,
            security=denied_stock_right_usage.stock_right_security,
        )

        for broker_id, used_volume in used_volume_by_broker.items():
            self._change_security_volume(
                security=denied_stock_right_usage.stock_right_security,
                broker_id=broker_id,
                volume_change=used_volume * -1,
                tradable_volume_change=used_volume * -1,
            )
            self._change_security_volume(
                security=denied_stock_right_usage.original_security,
                broker_id=broker_id,
                volume_change=used_volume,
                non_tradable_volume_change=used_volume,
            )

    def visit_stock_right_dismissal(self, stock_right_dismissal):
        dismissed_volume_by_broker = self._distribute_amount(
            volume=stock_right_dismissal.dismissed_volume,
            security=stock_right_dismissal.stock_right_security,
        )

        for broker_id in dismissed_volume_by_broker:
            dismissed_volume = dismissed_volume_by_broker.get(broker_id, 0)
            self._change_security_volume(
                security=stock_right_dismissal.stock_right_security,
                broker_id=broker_id,
                volume_change=dismissed_volume * -1,
                tradable_volume_change=dismissed_volume * -1,
            )

    def visit_underwrite_conversion(self, underwrite_conversion):
        converted_volume_by_broker = self._distribute_amount(
            volume=underwrite_conversion.volume,
            security=underwrite_conversion.underwrite_security,
        )

        for broker_id, converted_volume in converted_volume_by_broker.items():
            self._change_security_volume(
                security=underwrite_conversion.underwrite_security,
                broker_id=broker_id,
                volume_change=converted_volume * -1,
                tradable_volume_change=converted_volume * -1,
            )
            self._change_security_volume(
                security=underwrite_conversion.underlying_asset,
                broker_id=broker_id,
                volume_change=converted_volume,
                tradable_volume_change=converted_volume,
            )

    def visit_option_settlement(self, option_settlement):
        option_change_by_broker = self._distribute_amount(
            volume=option_settlement.get_option_volume_change(),
            security=option_settlement.security,
        )
        underlying_change_by_broker = self._distribute_amount(
            volume=option_settlement.get_underlying_asset_change(),
            security=option_settlement.security,
        )
        balance_change_by_broker = self._distribute_amount(
            volume=int(option_settlement.get_total_balance_change()),
            security=option_settlement.security,
        )

        for broker_id in (
            option_change_by_broker
            | underlying_change_by_broker
            | balance_change_by_broker
        ):
            self._change_security_volume(
                security=option_settlement.security,
                broker_id=broker_id,
                volume_change=option_change_by_broker.get(broker_id, 0),
                tradable_volume_change=option_change_by_broker.get(broker_id, 0),
            )
            self._change_security_volume(
                security=option_settlement.underlying_asset,
                broker_id=broker_id,
                volume_change=underlying_change_by_broker.get(broker_id, 0),
                tradable_volume_change=underlying_change_by_broker.get(broker_id, 0),
            )
            self._change_remaining_balance(
                broker_id,
                balance_change_by_broker.get(broker_id, 0),
            )

    def visit_cost_amendment(self, cost_amendment):
        cost_change_by_broker = self._distribute_amount(
            volume=int(cost_amendment.change_amount * -1),
            security=cost_amendment.security,
        )

        for broker_id, cost_change in cost_change_by_broker.items():
            self._change_remaining_balance(
                broker_id,
                cost_change,
            )

    def visit_dps(self, dps):
        pass

    def visit_receivable_transfer(self, receivable_transfer):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_checkout_and_deposit(self, checkout_and_deposit):
        pass

    def visit_checkout_and_withdrawal(self, checkout_and_withdrawal):
        pass

    def visit_income(self, income):
        pass

    def visit_financial_cost(self, financial_cost):
        pass

    def visit_portfolio_manager_commission(self, portfolio_manager_commission):
        pass

    def _distribute_amount(self, volume, security):
        security_entries = {}
        for broker_id, broker_asset in self._broker_asset_map.items():
            security_entry = broker_asset.securities.get(security.id)
            if security_entry:
                security_entries[broker_id] = security_entry

        volume = int(volume)

        remaining_weight = sum(
            security_entry.total_volume for security_entry in security_entries.values()
        )

        distributed_volume_by_broker = {}
        if remaining_weight == 0:
            return distributed_volume_by_broker

        for broker_id, security_entry in sorted(security_entries.items()):
            weight = security_entry.total_volume
            if weight == remaining_weight:
                broker_volume = volume
            else:
                broker_volume = int(volume * weight / remaining_weight)

            distributed_volume_by_broker[broker_id] = broker_volume
            volume -= broker_volume
            remaining_weight -= weight

        return distributed_volume_by_broker

    def _change_security_volume(
        self,
        security,
        broker_id,
        volume_change,
        tradable_volume_change=0,
        non_tradable_volume_change=0,
    ):
        broker_asset = self._get_broker_asset(broker_id)
        security_entry = broker_asset.securities.get(security.id)

        if security_entry is None:
            security_entry = SecurityPerBrokerEntry(
                security=security,
                target_datetime=self.target_datetime,
                total_volume=0,
                total_tradable_volume=0,
                total_non_tradable_volume=0,
            )
            broker_asset.securities[security.id] = security_entry

        security_entry.total_volume += volume_change
        security_entry.total_tradable_volume += tradable_volume_change
        security_entry.total_non_tradable_volume += non_tradable_volume_change

    def _change_remaining_balance(self, broker_id, amount):
        broker_asset = self._get_broker_asset(broker_id)
        broker_asset.remaining_balance += int(amount)

    def _get_broker_asset(self, broker_id):
        if broker_id not in self._broker_asset_map:
            self._broker_asset_map[broker_id] = BrokerAssets(
                broker=self.broker_repository.get_by_id(broker_id)
            )
        return self._broker_asset_map[broker_id]

    def get_broker_assets(self):
        broker_assets = []
        for broker_asset in self._broker_asset_map.values():
            securities = {
                security_id: security_entry
                for security_id, security_entry in broker_asset.securities.items()
                if security_entry.total_volume != 0
            }

            if broker_asset.remaining_balance == 0 and not securities:
                continue

            broker_assets.append(
                BrokerAssets(
                    broker=broker_asset.broker,
                    remaining_balance=broker_asset.remaining_balance,
                    securities=securities,
                )
            )

        return sorted(broker_assets, key=lambda broker_asset: broker_asset.broker.name)

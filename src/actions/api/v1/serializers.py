from rest_framework import serializers

from actions.buys.api.v1.serializers import BuyCreateSerializer
from actions.capital_raise.api.v1.serializers import CapitalRaiseSerializer
from actions.checkouts.serializers import (
    CheckoutAndWithdrawalSerializer,
    CheckoutAndDepositSerializer,
)
from actions.deposits.api.v1.serializers import DepositSerializer
from actions.dps.api.v1.serializers import DPSSerializer
from actions.financial_costs.api.v1.serializers import FinancialCostSerializer
from actions.models import BaseAction, ActionTypeChoice
from actions.portfolio_manager_commissions.api.v1.serializers import (
    PortfolioManagerCommissionSerializer,
)
from actions.sales.api.v1.serializers import SaleCreateSerializer
from actions.stock_right_dismissals.api.v1.serializers import (
    StockRightDismissalSerializer,
)
from actions.stock_right_usages.api.v1.serializers import StockRightUsageSerializer
from actions.visitors import DescriptionActionVisitor
from actions.withdrawals.api.v1.serializers import WithdrawalSerializer

ACTION_SERIALIZER_MAP = {
    ActionTypeChoice.DEPOSIT: DepositSerializer,
    ActionTypeChoice.WITHDRAWAL: WithdrawalSerializer,
    ActionTypeChoice.BUY: BuyCreateSerializer,
    ActionTypeChoice.SALE: SaleCreateSerializer,
    ActionTypeChoice.CAPITAL_RAISE: CapitalRaiseSerializer,
    ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: PortfolioManagerCommissionSerializer,
    ActionTypeChoice.FINANCIAL_COST: FinancialCostSerializer,
    ActionTypeChoice.DPS: DPSSerializer,
    ActionTypeChoice.CHECKOUT_AND_DEPOSIT: CheckoutAndDepositSerializer,
    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: CheckoutAndWithdrawalSerializer,
    ActionTypeChoice.STOCK_RIGHT_USAGE: StockRightUsageSerializer,
    ActionTypeChoice.STOCK_RIGHT_DISMISSAL: StockRightDismissalSerializer,
}


class GeneralPortfolioActionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True, source='uuid')
    details = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = BaseAction
        fields = ['action_type', 'datetime', 'id', 'details', 'description']

    def get_details(self, obj: BaseAction) -> dict:
        ActionSerializer = ACTION_SERIALIZER_MAP[obj.action_type]
        subclass_instance = obj.get_subclass_instance()
        data = ActionSerializer(subclass_instance).data
        data.pop('datetime', None)
        data.pop('uuid', None)
        return data

    def get_description(self, obj) -> str:
        visitor = DescriptionActionVisitor()
        return obj.accept(visitor)

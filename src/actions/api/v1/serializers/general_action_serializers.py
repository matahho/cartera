from django.db.models import Q, Sum
from rest_framework import serializers

from actions.buys.api.v1.serializers import BuyCreateSerializer
from actions.capital_raise.api.v1.serializers import (
    CapitalRaiseSerializer,
    CapitalRaiseRegistrationSerializer,
)
from actions.income.api.v1.serializers import IncomeSerializer
from actions.checkouts.api.v1.serializers import (
    CheckoutAndWithdrawalSerializer,
    CheckoutAndDepositSerializer,
)
from actions.deposits.api.v1.serializers import DepositSerializer
from actions.dps.api.v1.serializers import DPSSerializer
from actions.financial_costs.api.v1.serializers import FinancialCostSerializer
from actions.investment_yields.api.v1.serializers import YieldSerializer
from actions.models import BaseAction, ActionTypeChoice
from actions.option_settlements.api.v1.serializers import (
    OptionSettlementRetrieveSerializer,
)
from actions.portfolio_manager_commissions.api.v1.serializers import (
    PortfolioManagerCommissionSerializer,
)
from actions.sales.api.v1.serializers import SaleCreateSerializer
from actions.security_deposits.api.v1.serializers import SecurityDepositCreateSerializer
from actions.security_withdrawals.api.v1.serializers import (
    SecurityWithdrawalCreateSerializer,
)
from actions.denied_stock_right_usages.api.v1.serializers import (
    DeniedStockRightUsageSerializer,
)
from actions.stock_right_dismissals.api.v1.serializers import (
    StockRightDismissalSerializer,
)
from actions.stock_right_usages.api.v1.serializers import StockRightUsageSerializer
from actions.underwrites.api.v1.serializers import UnderwriteConversionSerializer
from actions.api.description_visitor import DescriptionActionVisitor
from actions.withdrawals.api.v1.serializers import WithdrawalSerializer
from actions.receivable_transfers.api.v1.serializers import (
    ReceivableTransferCreateSerializer,
)
from balance.models import BalanceChange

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
    ActionTypeChoice.SECURITY_DEPOSIT: SecurityDepositCreateSerializer,
    ActionTypeChoice.SECURITY_WITHDRAWAL: SecurityWithdrawalCreateSerializer,
    ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: CapitalRaiseRegistrationSerializer,
    ActionTypeChoice.INVESTMENT_YIELD: YieldSerializer,
    ActionTypeChoice.OPTION_SETTLEMENT: OptionSettlementRetrieveSerializer,
    ActionTypeChoice.UNDERWRITE_CONVERSION: UnderwriteConversionSerializer,
    ActionTypeChoice.INCOME: IncomeSerializer,
    ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: DeniedStockRightUsageSerializer,
    ActionTypeChoice.RECEIVABLE_TRANSFER: ReceivableTransferCreateSerializer,
}


class GeneralPortfolioActionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True, source='uuid')
    details = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()
    balance_change = serializers.IntegerField(read_only=True)

    class Meta:
        model = BaseAction
        fields = [
            'action_type',
            'datetime',
            'id',
            'details',
            'description',
            'balance_change',
            'remaining_balance',
        ]

    def get_details(self, obj: BaseAction) -> dict:
        ActionSerializer = ACTION_SERIALIZER_MAP[obj.action_type]
        subclass_instance = obj.get_subclass_related_instance()
        data = ActionSerializer(subclass_instance).data
        data.pop('datetime', None)
        data.pop('uuid', None)
        return data

    def get_description(self, obj) -> str:
        visitor = DescriptionActionVisitor()
        return obj.accept(visitor)

    def get_remaining_balance(self, obj) -> int:
        return int(
            BalanceChange.objects.filter(
                Q(datetime__date__lt=obj.datetime.date())
                | Q(
                    datetime__date=obj.datetime.date(),
                    datetime__lt=obj.datetime,
                )
                | Q(
                    datetime=obj.datetime,
                    action__created__lte=obj.created,
                ),
                portfolio=obj.portfolio,
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

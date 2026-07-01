from drf_spectacular.utils import PolymorphicProxySerializer, extend_schema_field
from rest_framework import serializers

from actions.api.description_visitor import DescriptionActionVisitor
from actions.buys.api.v1.serializers import BuyCreateSerializer
from actions.capital_raise.api.v1.serializers import (
    CapitalRaiseSerializer,
    CapitalRaiseRegistrationSerializer,
)
from actions.checkouts.api.v1.serializers import (
    CheckoutAndWithdrawalSerializer,
    CheckoutAndDepositSerializer,
)
from actions.cost_amendments.api.v1.serializers.serializer import (
    CostAmendmentCreateSerializer,
)
from actions.denied_stock_right_usages.api.v1.serializers import (
    DeniedStockRightUsageSerializer,
)
from actions.deposits.api.v1.serializers import DepositSerializer
from actions.dps.api.v1.serializers import DPSSerializer
from actions.financial_costs.api.v1.serializers import FinancialCostSerializer
from actions.income.api.v1.serializers import IncomeSerializer
from actions.investment_yields.api.v1.serializers import YieldSerializer
from actions.models import BaseAction, ActionTypeChoice
from actions.option_settlements.api.v1.serializers import (
    OptionSettlementRetrieveSerializer,
)
from actions.portfolio_manager_commissions.api.v1.serializers import (
    PortfolioManagerCommissionSerializer,
)
from actions.receivable_transfers.api.v1.serializers import (
    ReceivableTransferCreateSerializer,
)
from actions.sales.api.v1.serializers import SaleCreateSerializer
from actions.security_deposits.api.v1.serializers import SecurityDepositCreateSerializer
from actions.security_withdrawals.api.v1.serializers import (
    SecurityWithdrawalCreateSerializer,
)
from actions.stock_right_dismissals.api.v1.serializers import (
    StockRightDismissalSerializer,
)
from actions.stock_right_usages.api.v1.serializers import StockRightUsageSerializer
from actions.underwrites.api.v1.serializers import UnderwriteConversionSerializer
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
    ActionTypeChoice.SECURITY_DEPOSIT: SecurityDepositCreateSerializer,
    ActionTypeChoice.SECURITY_WITHDRAWAL: SecurityWithdrawalCreateSerializer,
    ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: CapitalRaiseRegistrationSerializer,
    ActionTypeChoice.INVESTMENT_YIELD: YieldSerializer,
    ActionTypeChoice.OPTION_SETTLEMENT: OptionSettlementRetrieveSerializer,
    ActionTypeChoice.UNDERWRITE_CONVERSION: UnderwriteConversionSerializer,
    ActionTypeChoice.INCOME: IncomeSerializer,
    ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: DeniedStockRightUsageSerializer,
    ActionTypeChoice.RECEIVABLE_TRANSFER: ReceivableTransferCreateSerializer,
    ActionTypeChoice.COST_AMENDMENT: CostAmendmentCreateSerializer,
}


def _get_action_details_schema_serializers():
    action_details_excluded_fields = {'datetime', 'uuid', 'portfolio'}

    serializers_map = {}
    for action_type, ActionSerializer in ACTION_SERIALIZER_MAP.items():
        serializer = ActionSerializer()
        fields = [
            field_name
            for field_name, field in serializer.fields.items()
            if field_name not in action_details_excluded_fields
            and not field.write_only
            and not isinstance(field, serializers.HiddenField)
        ]
        component_name = ''.join(word.capitalize() for word in action_type.split('_'))
        Meta = type(
            'Meta',
            (ActionSerializer.Meta,),
            {'fields': fields, 'exclude': None},
        )
        serializers_map[action_type] = type(
            f'{component_name}ActionDetailsSerializer',
            (ActionSerializer,),
            {'Meta': Meta},
        )
    return serializers_map


ActionDetailsSchemaSerializer = PolymorphicProxySerializer(
    component_name='ActionDetails',
    serializers=_get_action_details_schema_serializers,
    resource_type_field_name=None,
)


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

    @extend_schema_field(ActionDetailsSchemaSerializer)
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
        return None  # Populated outside

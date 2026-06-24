from django.db.models import Sum, Max

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from brokers.repository import BrokerRepository


class CommonActionsQueryUtilsMixin:
    @classmethod
    def _get_aggregated_buys(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        **extra_filter_kwargs
    ):
        security_map = {item.id: item for item in securities_with_trade_market}
        buy_data = (
            Buy.objects.filter(
                re_portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
            .values('datetime', 'security_id')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
                modified=Max('modified'),
                broker_id=Max('broker_id'),
                cashback_amount=Sum('cashback_amount'),
                brokers_commission_amount=Sum('brokers_commission_amount'),
                bourse_retail_trades_commission_amount=Sum(
                    'bourse_retail_trades_commission_amount'
                ),
                central_depository_commission_amount=Sum(
                    'central_depository_commission_amount'
                ),
                IT_management_commission_amount=Sum('IT_management_commission_amount'),
                bourse_supervision_commission_amount=Sum(
                    'bourse_supervision_commission_amount'
                ),
                rayan_commission_amount=Sum('rayan_commission_amount'),
                tax_commission_amount=Sum('tax_commission_amount'),
            )
        )
        buys = []
        broker_repo = BrokerRepository()
        for item in buy_data:
            buys.append(
                Buy(
                    action_type=ActionTypeChoice.BUY,
                    datetime=item['datetime'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=portfolio,
                    security=security_map[item['security_id']],
                    modified=item['modified'],
                    broker=broker_repo.get_by_id(item['broker_id']),
                    cashback_amount=item.get('cashback_amount'),
                    brokers_commission_amount=item.get('brokers_commission_amount'),
                    bourse_retail_trades_commission_amount=item.get(
                        'bourse_retail_trades_commission_amount'
                    ),
                    central_depository_commission_amount=item.get(
                        'central_depository_commission_amount'
                    ),
                    IT_management_commission_amount=item.get(
                        'IT_management_commission_amount'
                    ),
                    bourse_supervision_commission_amount=item.get(
                        'bourse_supervision_commission_amount'
                    ),
                    rayan_commission_amount=item.get('rayan_commission_amount'),
                    tax_commission_amount=item.get('tax_commission_amount'),
                )
            )
        return buys

    @classmethod
    def _get_buys(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        aggregate_trades,
        *args,
        **extra_filter_kwargs
    ):
        if aggregate_trades:
            return cls._get_aggregated_buys(
                portfolio,
                securities_with_trade_market,
                target_datetime,
                **extra_filter_kwargs
            )
        security_map = {item.id: item for item in securities_with_trade_market}
        buys = Buy.objects.filter(
            re_portfolio=portfolio,
            security__in=securities_with_trade_market,
            datetime__lte=target_datetime,
            **extra_filter_kwargs
        )
        broker_repo = BrokerRepository()
        for item in buys:
            item.security = security_map[item.security_id]
            item.broker = broker_repo.get_by_id(item.broker_id)
        return buys

    @classmethod
    def _get_sales(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        aggregate_trades,
        *args,
        **extra_filter_kwargs
    ):
        if aggregate_trades:
            return cls._get_aggregated_sales(
                portfolio,
                securities_with_trade_market,
                target_datetime,
                **extra_filter_kwargs
            )
        security_map = {item.id: item for item in securities_with_trade_market}
        sales = Sale.objects.filter(
            security__in=securities_with_trade_market,
            datetime__lte=target_datetime,
            re_portfolio=portfolio,
            **extra_filter_kwargs
        )
        broker_repo = BrokerRepository()
        for item in sales:
            item.security = security_map[item.security_id]
            item.broker = broker_repo.get_by_id(item.broker_id)
        return sales

    @classmethod
    def _get_aggregated_sales(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        **extra_filter_kwargs
    ):
        security_map = {item.id: item for item in securities_with_trade_market}
        sale_data = (
            Sale.objects.filter(
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                re_portfolio=portfolio,
                **extra_filter_kwargs
            )
            .values('datetime', 'security_id')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
                modified=Max('modified'),
                broker_id=Max('broker_id'),
                cashback_amount=Sum('cashback_amount'),
                brokers_commission_amount=Sum('brokers_commission_amount'),
                bourse_retail_trades_commission_amount=Sum(
                    'bourse_retail_trades_commission_amount'
                ),
                central_depository_commission_amount=Sum(
                    'central_depository_commission_amount'
                ),
                IT_management_commission_amount=Sum('IT_management_commission_amount'),
                bourse_supervision_commission_amount=Sum(
                    'bourse_supervision_commission_amount'
                ),
                rayan_commission_amount=Sum('rayan_commission_amount'),
                tax_commission_amount=Sum('tax_commission_amount'),
            )
        )
        sales = []
        broker_repo = BrokerRepository()
        for item in sale_data:
            sales.append(
                Sale(
                    action_type=ActionTypeChoice.SALE,
                    datetime=item['datetime'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=portfolio,
                    security=security_map[item['security_id']],
                    modified=item['modified'],
                    broker=broker_repo.get_by_id(item['broker_id']),
                    cashback_amount=item.get('cashback_amount'),
                    brokers_commission_amount=item.get('brokers_commission_amount'),
                    bourse_retail_trades_commission_amount=item.get(
                        'bourse_retail_trades_commission_amount'
                    ),
                    central_depository_commission_amount=item.get(
                        'central_depository_commission_amount'
                    ),
                    IT_management_commission_amount=item.get(
                        'IT_management_commission_amount'
                    ),
                    bourse_supervision_commission_amount=item.get(
                        'bourse_supervision_commission_amount'
                    ),
                    rayan_commission_amount=item.get('rayan_commission_amount'),
                    tax_commission_amount=item.get('tax_commission_amount'),
                )
            )
        return sales

    @classmethod
    def _get_security_deposits(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            SecurityDeposit.objects.filter(
                re_portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_security_withdrawals(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            SecurityWithdrawal.objects.filter(
                re_portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_cost_amendments(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            CostAmendment.objects.filter(
                re_portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )

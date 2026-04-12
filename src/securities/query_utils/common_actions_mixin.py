from django.db.models import Sum, Max

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal


class CommonActionsQueryUtilsMixin:
    @classmethod
    def _get_buys(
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
            )
        )
        buys = []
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
                )
            )
        return buys

    @classmethod
    def _get_sales(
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
            )
        )
        sales = []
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
                )
            )
        return sales

    @classmethod
    def _get_security_deposits(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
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

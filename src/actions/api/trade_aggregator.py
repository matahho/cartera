import operator
from functools import reduce

from django.db.models import (
    OuterRef,
    Subquery,
    Max,
)
from django.db.models import (
    Q,
    Sum,
    F,
    Value,
    PositiveBigIntegerField,
    ExpressionWrapper,
)
from django.db.models.functions import Greatest, Coalesce
from django.forms import NullBooleanField
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.response import Response

from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from balance.models import BalanceChange


class AggregatedTradeListModelMixin:
    aggregate_trades_kwargs = 'aggregate_trades'

    def _aggregate_trade_data(self, trade_model_class, leaders):
        if not leaders:
            return {}

        filters = [
            Q(
                portfolio_id=obj.portfolio_id,
                datetime=obj.datetime,
                security_id=obj.security_id_annotated,
            )
            for obj in leaders
        ]
        query_filter = reduce(operator.or_, filters)

        from django.db.models import FloatField

        trades = (
            trade_model_class.objects.filter(query_filter)
            .values('portfolio_id', 'datetime', 'security_id')
            .annotate(
                agg_volume=Sum('volume'),
                agg_total_value=Sum('total_value'),
                agg_price=ExpressionWrapper(
                    Sum(F('inoperative_price') * F('volume'))
                    / Greatest(Sum('volume'), Value(1)),
                    output_field=PositiveBigIntegerField(),
                ),
                agg_balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                ),
            )
        )

        return {
            (item['portfolio_id'], item['datetime'], item['security_id']): item
            for item in trades
        }

    def get_aggregated_trades_queryset(self, actions_queryset):
        trade_types = [ActionTypeChoice.BUY, ActionTypeChoice.SALE]
        qs = actions_queryset.annotate(
            security_id_annotated=Coalesce('buy__security', 'sale__security')
        )
        leader_subquery = (
            qs.filter(
                action_type__in=trade_types,
                datetime=OuterRef('datetime'),
                portfolio=OuterRef('portfolio'),
                action_type=OuterRef('action_type'),
                security_id_annotated=OuterRef('security_id_annotated'),
            )
            .order_by()
            .values('datetime', 'portfolio', 'action_type', 'security_id_annotated')
            .annotate(leader_pk=Max('pk'))
            .values('leader_pk')
        )
        return qs.filter(
            ~Q(action_type__in=trade_types) | Q(pk__in=Subquery(leader_subquery))
        ).order_by('-datetime', '-created')

    def enrich_action_list(self, action_list):
        buy_leaders = [x for x in action_list if x.action_type == ActionTypeChoice.BUY]
        sale_leaders = [
            x for x in action_list if x.action_type == ActionTypeChoice.SALE
        ]

        buy_stats_map = self._aggregate_trade_data(Buy, buy_leaders)
        sale_stats_map = self._aggregate_trade_data(Sale, sale_leaders)

        for action in action_list:
            if action.action_type == ActionTypeChoice.BUY:
                aggregated_buy = buy_stats_map.get(
                    (action.portfolio_id, action.datetime, action.security_id_annotated)
                )
                action.buy.volume = aggregated_buy['agg_volume']
                action.buy.total_value = aggregated_buy['agg_total_value']
                action.buy.inoperative_price = aggregated_buy['agg_price']
                action.balance_change = aggregated_buy['agg_balance_change']

            if action.action_type == ActionTypeChoice.SALE:
                aggregated_sale = sale_stats_map.get(
                    (action.portfolio_id, action.datetime, action.security_id_annotated)
                )
                action.sale.volume = aggregated_sale['agg_volume']
                action.sale.total_value = aggregated_sale['agg_total_value']
                action.sale.inoperative_price = aggregated_sale['agg_price']
                action.balance_change = aggregated_sale['agg_balance_change']

        return action_list

    def _is_aggregated_trades(self):
        return (
            self.aggregate_trades_kwargs in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.aggregate_trades_kwargs]
            )
        )

    def all_portfolio_actions_with_aggregated_trades(self, queryset):
        page = self.paginate_queryset(queryset)
        if page is not None:
            page = self.enrich_action_list(page)
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            data = self.populate_remaining_balance(data, page[0] if page else None)
            return self.get_paginated_response(data)

        data = self.enrich_action_list(queryset)
        serializer = self.get_serializer(data, many=True)
        data = serializer.data
        data = self.populate_remaining_balance(data, queryset[0] if queryset else None)
        return Response(data)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='aggregate_trades',
                location=OpenApiParameter.QUERY,
                description='Aggregate all proper trades',
                required=False,
                type=bool,
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        if self._is_aggregated_trades():
            queryset = self.filter_queryset(self.get_queryset())
            aggregated_queryset = self.get_aggregated_trades_queryset(queryset)
            return self.all_portfolio_actions_with_aggregated_trades(
                aggregated_queryset
            )

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            data = self.populate_remaining_balance(data, page[0] if queryset else None)
            return self.get_paginated_response(data)
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        data = self.populate_remaining_balance(data, queryset[0] if queryset else None)
        return Response(data)

    def populate_remaining_balance(self, data, first_action):
        if not data:
            return data
        initial_balance = int(
            BalanceChange.objects.filter(
                Q(datetime__date__lt=first_action.datetime.date())
                | Q(
                    datetime__date=first_action.datetime.date(),
                    datetime__lt=first_action.datetime,
                )
                | Q(
                    datetime=first_action.datetime,
                    action__created__lte=first_action.created,
                ),
                portfolio=first_action.portfolio,
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )
        remaining_balance = initial_balance

        for item in data:
            item['remaining_balance'] = int(remaining_balance)
            remaining_balance = remaining_balance - item['balance_change']

        return data

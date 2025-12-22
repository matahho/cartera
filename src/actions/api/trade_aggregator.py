from django.db import models
from django.db.models import (
    F,
    Sum,
    Value,
    CharField,
    Max,
    IntegerField,
    ExpressionWrapper,
)
from django.db.models.functions import Cast, Greatest
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.response import Response

from actions.buys.models import Buy
from actions.models import TradeTypeChoices, BaseAction
from actions.sales.models import Sale
from django.forms import NullBooleanField


class AggregatedTradeListModelMixin:
    aggregate_trades_kwargs = 'aggregate_trades'

    def _aggregate_sales_queryset(self, actions_queryset):
        qs = actions_queryset.filter(sale__isnull=False)

        aggregated_sales = (
            qs.annotate(
                security=F('sale__security'),
                annotated_datetime=F('datetime'),
                annotated_portfolio=F('portfolio'),
            )
            .values('security', 'annotated_datetime', 'annotated_portfolio')
            .annotate(
                volume=Sum('sale__volume'),
                total_value=Sum('sale__total_value'),
                inoperative_price=ExpressionWrapper(
                    Sum(F('sale__inoperative_price') * F('sale__volume'))
                    / Greatest(Sum('sale__volume'), Value(1)),
                    output_field=models.PositiveBigIntegerField(),
                ),
                annotated_action_type=Value(
                    TradeTypeChoices.SALE, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
            )
            .order_by()
        )
        return aggregated_sales

    def _aggregate_buys_queryset(self, actions_queryset):
        qs = actions_queryset.filter(buy__isnull=False)
        aggregated_buys = (
            qs.annotate(
                security=F('buy__security'),
                annotated_datetime=F('datetime'),
                annotated_portfolio=F('buy__portfolio'),
            )
            .values('security', 'annotated_datetime', 'annotated_portfolio')
            .annotate(
                volume=Sum('buy__volume'),
                total_value=Sum('buy__total_value'),
                inoperative_price=ExpressionWrapper(
                    Sum(F('buy__inoperative_price') * F('buy__volume'))
                    / Greatest(Sum('buy__volume'), Value(1)),
                    output_field=models.PositiveBigIntegerField(),
                ),
                annotated_action_type=Value(
                    TradeTypeChoices.BUY, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
            )
            .order_by()
        )
        return aggregated_buys

    def _aggregate_non_trade_queryset(self, actions_queryset):
        qs = actions_queryset.exclude(
            action_type__in=[TradeTypeChoices.BUY, TradeTypeChoices.SALE]
        )
        non_trade_actions = qs.annotate(
            security=Value('0', output_field=CharField()),
            annotated_datetime=F('datetime'),
            annotated_portfolio=F('portfolio'),
            volume=Value('0', output_field=IntegerField()),
            total_value=Value('0', output_field=IntegerField()),
            inoperative_price=Value('0', output_field=IntegerField()),
            annotated_action_type=F('action_type'),
            annotated_uuid=Cast(F('uuid'), output_field=CharField()),
            annotated_created=F('created'),
        ).values(
            'security',
            'annotated_datetime',
            'annotated_portfolio',
            'volume',
            'total_value',
            'inoperative_price',
            'annotated_action_type',
            'annotated_uuid',
            'annotated_created',
        )
        return non_trade_actions

    def get_aggregated_trades_queryset(self, actions_queryset):
        aggregated_buys = self._aggregate_buys_queryset(actions_queryset)
        aggregated_sales = self._aggregate_sales_queryset(actions_queryset)
        others = self._aggregate_non_trade_queryset(actions_queryset)

        return (
            aggregated_buys.union(aggregated_sales)
            .union(others)
            .order_by('-annotated_datetime', '-annotated_created')
        )

    def create_trades_in_memory(self, actions_queryset):
        actions = []
        for item in actions_queryset:
            if item['annotated_action_type'] not in [
                TradeTypeChoices.BUY,
                TradeTypeChoices.SALE,
            ]:
                action = BaseAction.objects.get(uuid=item['annotated_uuid'])
                action.balance_change = (
                    item['balance_change'] if 'balance_change' in item.keys() else None
                )
                actions.append(action)
                continue

            base_action = BaseAction(
                action_type=item['annotated_action_type'],
                datetime=item['annotated_datetime'],
                created=item['annotated_created'],
                portfolio_id=item['annotated_portfolio'],
            )
            if item['annotated_action_type'] == TradeTypeChoices.BUY:
                base_action.buy = Buy(
                    security_id=item['security'],
                    datetime=item['annotated_datetime'],
                    volume=item['volume'],
                    total_value=item['total_value'],
                    inoperative_price=item['inoperative_price'],
                    action_type=TradeTypeChoices.BUY,
                    created=item['annotated_created'],
                    portfolio_id=item['annotated_portfolio'],
                )
            elif item['annotated_action_type'] == TradeTypeChoices.SALE:
                base_action.sale = Sale(
                    security_id=item['security'],
                    datetime=item['annotated_datetime'],
                    volume=item['volume'],
                    total_value=item['total_value'],
                    inoperative_price=item['inoperative_price'],
                    action_type=TradeTypeChoices.SALE,
                    created=item['annotated_created'],
                    portfolio_id=item['annotated_portfolio'],
                )
            base_action.balance_change = (
                item['balance_change'] if 'balance_change' in item.keys() else None
            )
            actions.append(base_action)

        return actions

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
            page = self.create_trades_in_memory(page)
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        data = self.create_trades_in_memory(queryset)
        serializer = self.get_serializer(data, many=True)
        return Response(serializer.data)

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
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

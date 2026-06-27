from django.db.models import (
    Max,
    CharField,
    IntegerField,
    FloatField,
)
from django.db.models import (
    Q,
    Sum,
    F,
    Value,
    PositiveBigIntegerField,
    ExpressionWrapper,
)
from django.db.models.functions import Greatest, Coalesce, Cast
from django.forms import NullBooleanField
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.response import Response

from actions.buys.models import Buy
from actions.models import TradeTypeChoices, BaseAction, ActionTypeChoice
from actions.sales.models import Sale
from balance.models import BalanceChange
from securities.models import Security


class AggregatedTradeListModelMixin:
    aggregate_trades_kwargs = 'aggregate_trades'

    def get_aggregated_trades_dicts(self, actions_queryset):
        qs = actions_queryset.filter(action_type=ActionTypeChoice.SALE)
        # Explicit annotations are needed in order to be able to have the same order of columns to be able to use union
        aggregated_sales = (
            qs.annotate(
                security=F('sale__security'),
                annotated_broker_id=F('sale__broker_id'),
                annotated_datetime=F('datetime'),
                annotated_portfolio=F('portfolio'),
            )
            .values(
                'security',
                'annotated_broker_id',
                'annotated_datetime',
                'annotated_portfolio',
            )
            .annotate(
                volume=Sum('sale__volume'),
                total_value=Sum('sale__total_value'),
                inoperative_price=ExpressionWrapper(
                    Sum(F('sale__inoperative_price') * F('sale__volume'))
                    / Greatest(Sum('sale__volume'), Value(1)),
                    output_field=PositiveBigIntegerField(),
                ),
                annotated_action_type=Value(
                    TradeTypeChoices.SALE, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
                annotated_brokers_commission_amount=Sum(
                    'sale__brokers_commission_amount'
                ),
                annotated_bourse_retail_trades_commission_amount=Sum(
                    'sale__bourse_retail_trades_commission_amount'
                ),
                annotated_central_depository_commission_amount=Sum(
                    'sale__central_depository_commission_amount'
                ),
                annotated_IT_management_commission_amount=Sum(
                    'sale__IT_management_commission_amount'
                ),
                annotated_bourse_supervision_commission_amount=Sum(
                    'sale__bourse_supervision_commission_amount'
                ),
                annotated_rayan_commission_amount=Sum('sale__rayan_commission_amount'),
                annotated_tax_commission_amount=Sum('sale__tax_commission_amount'),
                annotated_cashback_amount=Sum('sale__cashback_amount'),
                balance_change=Sum('sale__total_value'),
            )
            .order_by()
        )

        qs = actions_queryset.filter(action_type=ActionTypeChoice.BUY)

        aggregated_buys = (
            qs.annotate(
                security=F('buy__security'),
                annotated_broker_id=F('buy__broker_id'),
                annotated_datetime=F('datetime'),
                annotated_portfolio=F('buy__portfolio'),
            )
            .values(
                'security',
                'annotated_broker_id',
                'annotated_datetime',
                'annotated_portfolio',
            )
            .annotate(
                volume=Sum('buy__volume'),
                total_value=Sum('buy__total_value'),
                inoperative_price=ExpressionWrapper(
                    Sum(F('buy__inoperative_price') * F('buy__volume'))
                    / Greatest(Sum('buy__volume'), Value(1)),
                    output_field=PositiveBigIntegerField(),
                ),
                annotated_action_type=Value(
                    TradeTypeChoices.BUY, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
                annotated_brokers_commission_amount=Sum(
                    'buy__brokers_commission_amount'
                ),
                annotated_bourse_retail_trades_commission_amount=Sum(
                    'buy__bourse_retail_trades_commission_amount'
                ),
                annotated_central_depository_commission_amount=Sum(
                    'buy__central_depository_commission_amount'
                ),
                annotated_IT_management_commission_amount=Sum(
                    'buy__IT_management_commission_amount'
                ),
                annotated_bourse_supervision_commission_amount=Sum(
                    'buy__bourse_supervision_commission_amount'
                ),
                annotated_rayan_commission_amount=Sum('buy__rayan_commission_amount'),
                annotated_tax_commission_amount=Sum('buy__tax_commission_amount'),
                annotated_cashback_amount=Sum('buy__cashback_amount'),
                balance_change=Sum('buy__total_value') * -1,
            )
            .order_by()
        )

        qs = actions_queryset.exclude(
            action_type__in=[TradeTypeChoices.BUY, TradeTypeChoices.SALE]
        )
        non_trade_actions = (
            qs.annotate(
                security=Value('0', output_field=CharField()),
                annotated_broker_id=Value('0', output_field=IntegerField()),
                annotated_datetime=F('datetime'),
                annotated_portfolio=F('portfolio'),
                volume=Value('0', output_field=IntegerField()),
                total_value=Value('0', output_field=IntegerField()),
                inoperative_price=Value('0', output_field=IntegerField()),
                annotated_action_type=F('action_type'),
                annotated_uuid=Cast(F('uuid'), output_field=CharField()),
                annotated_created=F('created'),
                annotated_brokers_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_bourse_retail_trades_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_central_depository_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_IT_management_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_bourse_supervision_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_rayan_commission_amount=Value(
                    '0', output_field=IntegerField()
                ),
                annotated_tax_commission_amount=Value('0', output_field=IntegerField()),
                annotated_cashback_amount=Value('0', output_field=IntegerField()),
            ).values(
                'security',
                'annotated_broker_id',
                'annotated_datetime',
                'annotated_portfolio',
                'volume',
                'total_value',
                'inoperative_price',
                'annotated_action_type',
                'annotated_uuid',
                'annotated_created',
                'annotated_brokers_commission_amount',
                'annotated_bourse_retail_trades_commission_amount',
                'annotated_central_depository_commission_amount',
                'annotated_IT_management_commission_amount',
                'annotated_bourse_supervision_commission_amount',
                'annotated_rayan_commission_amount',
                'annotated_tax_commission_amount',
                'annotated_cashback_amount',
            )
        ).annotate(balance_change=Value(0, output_field=FloatField()))
        return (
            aggregated_buys.union(aggregated_sales)
            .union(non_trade_actions)
            .order_by('-annotated_datetime', '-annotated_created')
        )

    def _create_action_objects_from_dict(self, actions_dicts):
        trades_dict = []
        other_actions_dict = []
        for action in actions_dicts:
            if action['annotated_action_type'] in [
                TradeTypeChoices.BUY,
                TradeTypeChoices.SALE,
            ]:
                trades_dict.append(action)
            else:
                other_actions_dict.append(action)

        trades_security_ids = set([trade['security'] for trade in trades_dict])
        securities_dict = Security.objects.filter(pk__in=trades_security_ids).in_bulk(
            field_name='id'
        )
        trades = []
        for item in trades_dict:
            base_action = BaseAction(
                action_type=item['annotated_action_type'],
                datetime=item['annotated_datetime'],
                created=item['annotated_created'],
                portfolio_id=item['annotated_portfolio'],
            )

            base_action.balance_change = item.get('balance_change')

            if item['annotated_action_type'] == TradeTypeChoices.BUY:
                base_action.buy = Buy(
                    security_id=item['security'],
                    security=securities_dict[item['security']],
                    datetime=item['annotated_datetime'],
                    volume=item['volume'],
                    total_value=item['total_value'],
                    inoperative_price=item['inoperative_price'],
                    action_type=TradeTypeChoices.BUY,
                    created=item['annotated_created'],
                    portfolio_id=item['annotated_portfolio'],
                    broker_id=item['annotated_broker_id'],
                    brokers_commission_amount=item[
                        'annotated_brokers_commission_amount'
                    ],
                    bourse_retail_trades_commission_amount=item[
                        'annotated_bourse_retail_trades_commission_amount'
                    ],
                    central_depository_commission_amount=item[
                        'annotated_central_depository_commission_amount'
                    ],
                    IT_management_commission_amount=item[
                        'annotated_IT_management_commission_amount'
                    ],
                    bourse_supervision_commission_amount=item[
                        'annotated_bourse_supervision_commission_amount'
                    ],
                    rayan_commission_amount=item['annotated_rayan_commission_amount'],
                    tax_commission_amount=item['annotated_tax_commission_amount'],
                    cashback_amount=item['annotated_cashback_amount'],
                )
            if item['annotated_action_type'] == TradeTypeChoices.SALE:
                base_action.sale = Sale(
                    security_id=item['security'],
                    security=securities_dict[item['security']],
                    datetime=item['annotated_datetime'],
                    volume=item['volume'],
                    total_value=item['total_value'],
                    inoperative_price=item['inoperative_price'],
                    action_type=TradeTypeChoices.SALE,
                    created=item['annotated_created'],
                    portfolio_id=item['annotated_portfolio'],
                    broker_id=item['annotated_broker_id'],
                    brokers_commission_amount=item[
                        'annotated_brokers_commission_amount'
                    ],
                    bourse_retail_trades_commission_amount=item[
                        'annotated_bourse_retail_trades_commission_amount'
                    ],
                    central_depository_commission_amount=item[
                        'annotated_central_depository_commission_amount'
                    ],
                    IT_management_commission_amount=item[
                        'annotated_IT_management_commission_amount'
                    ],
                    bourse_supervision_commission_amount=item[
                        'annotated_bourse_supervision_commission_amount'
                    ],
                    rayan_commission_amount=item['annotated_rayan_commission_amount'],
                    tax_commission_amount=item['annotated_tax_commission_amount'],
                    cashback_amount=item['annotated_cashback_amount'],
                )

            trades.append(base_action)

        other_actions = (
            BaseAction.objects.prefetch_subclasses_and_their_security_relations()
            .filter(uuid__in=[item['annotated_uuid'] for item in other_actions_dict])
            .annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                ),
            )
        )
        actions = list(other_actions) + trades
        actions = sorted(
            actions, key=lambda action: (action.datetime, action.created), reverse=True
        )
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
            page = self._create_action_objects_from_dict(page)
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            data = self.populate_remaining_balance(data, page[-1] if page else None)
            return self.get_paginated_response(data)

        objs = self._create_action_objects_from_dict(queryset)
        serializer = self.get_serializer(objs, many=True)
        data = serializer.data
        data = self.populate_remaining_balance(data, objs[-1] if objs else None)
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
            aggregated_queryset = self.get_aggregated_trades_dicts(queryset)
            return self.all_portfolio_actions_with_aggregated_trades(
                aggregated_queryset
            )

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            data = self.populate_remaining_balance(data, page[-1] if queryset else None)
            return self.get_paginated_response(data)
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        data = self.populate_remaining_balance(
            data, queryset.last() if queryset else None
        )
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
                ),
                portfolio=first_action.portfolio,
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )
        remaining_balance = initial_balance

        for item in reversed(data):
            remaining_balance = item['remaining_balance'] = (
                int(remaining_balance) + item['balance_change']
            )

        return data

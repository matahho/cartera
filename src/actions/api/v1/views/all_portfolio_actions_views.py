from django.db.models import (
    F,
    Sum,
    Avg,
    Value,
    CharField,
    IntegerField,
    Max,
    FloatField,
)
from django.db.models.functions import Cast, Coalesce
from django.forms import NullBooleanField
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from actions.api.filters import AllActionsFilter
from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.buys.models import Buy
from actions.models import BaseAction, TradeTypeChoices
from actions.sales.models import Sale
from core.paginators import CarteraPageNumberPagination
from portfolios.view_mixins import BasePortfolioViewMixin


class AllPortfolioActionsListAPIView(BasePortfolioViewMixin, ListAPIView):
    queryset = BaseAction.objects.all().order_by('-datetime', '-created')
    serializer_class = GeneralPortfolioActionSerializer
    pagination_class = CarteraPageNumberPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AllActionsFilter
    aggregate_trades_kwargs = 'aggregate_trades'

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
    def get(self, request, *args, **kwargs):
        if self._is_aggregated_trades():
            queryset = self.filter_queryset(self.get_queryset())
            aggregated_queryset = self._get_aggregated_queryset(queryset)
            return self.all_portfolio_actions_with_aggregated_trades(
                aggregated_queryset
            )

        return super().list(request, *args, **kwargs)

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .prefetch_related('balance_changes')
            .annotate(
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                )
            )
        )

    def all_portfolio_actions_with_aggregated_trades(self, queryset):
        page = self.paginate_queryset(queryset)
        if page is not None:
            page = self.create_in_memory(page)
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def _get_aggregated_queryset(self, queryset):
        aggregated_buys = self._aggregate_buys_queryset(queryset)
        aggregated_sales = self._aggregate_sales_queryset(queryset)

        others = (
            queryset.exclude(
                action_type__in=[TradeTypeChoices.BUY, TradeTypeChoices.SALE]
            )
            .prefetch_related('balance_changes__change_amount')
            .annotate(
                security=Value('0', output_field=CharField()),
                annotated_datetime=F('datetime'),
                volume=Value('0', output_field=IntegerField()),
                total_value=Value('0', output_field=IntegerField()),
                inoperative_price=Value('0', output_field=IntegerField()),
                annotated_action_type=F('action_type'),
                annotated_uuid=Cast(F('uuid'), output_field=CharField()),
                annotated_created=F('created'),
                balance_change=Coalesce(
                    Sum('balance_changes__change_amount'),
                    Value(0, output_field=FloatField()),
                ),
            )
            .values(
                'security',
                'annotated_datetime',
                'volume',
                'total_value',
                'inoperative_price',
                'annotated_action_type',
                'annotated_uuid',
                'annotated_created',
                'balance_change',
            )
        )
        return (
            aggregated_buys.union(aggregated_sales)
            .union(others)
            .order_by('annotated_datetime', 'annotated_created')
        )

    def _aggregate_buys_queryset(self, queryset):
        aggregated_buys = (
            queryset.filter(buy__isnull=False)
            .annotate(
                security=F('buy__security'),
                annotated_datetime=F('datetime'),
            )
            .values('security', 'annotated_datetime')
            .prefetch_related('balance_changes__change_amount')
            .annotate(
                volume=Sum('buy__volume'),
                total_value=Sum('buy__total_value'),
                inoperative_price=Avg('buy__inoperative_price'),
                annotated_action_type=Value(
                    TradeTypeChoices.BUY, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
                balance_change=Sum('balance_changes__change_amount'),
            )
            .order_by()
        )
        return aggregated_buys

    def _aggregate_sales_queryset(self, queryset):
        aggregated_sales = (
            queryset.filter(sale__isnull=False)
            .annotate(
                security=F('sale__security'),
                annotated_datetime=F('datetime'),
            )
            .values('security', 'annotated_datetime')
            .prefetch_related('balance_changes__change_amount')
            .annotate(
                volume=Sum('sale__volume'),
                total_value=Sum('sale__total_value'),
                inoperative_price=Avg('sale__inoperative_price'),
                annotated_action_type=Value(
                    TradeTypeChoices.SALE, output_field=CharField()
                ),
                annotated_uuid=Cast(Value('0'), output_field=CharField()),
                annotated_created=Max('created'),
                balance_change=Sum('balance_changes__change_amount'),
            )
            .order_by()
        )
        return aggregated_sales

    def _is_aggregated_trades(self):
        return (
            self.aggregate_trades_kwargs in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.aggregate_trades_kwargs]
            )
        )

    def create_in_memory(self, queryset):
        actions = []
        for item in queryset:
            if item['annotated_action_type'] not in [
                TradeTypeChoices.BUY,
                TradeTypeChoices.SALE,
            ]:
                action = BaseAction.objects.get(uuid=item['annotated_uuid'])
                action.balance_change = item['balance_change']
                actions.append(action)
                continue

            base_action = BaseAction(
                action_type=item['annotated_action_type'],
                datetime=item['annotated_datetime'],
                created=item['annotated_created'],
                portfolio=self.request.portfolio,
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
                    portfolio=self.request.portfolio,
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
                    portfolio=self.request.portfolio,
                )
            base_action.balance_change = item['balance_change']
            actions.append(base_action)

        return actions

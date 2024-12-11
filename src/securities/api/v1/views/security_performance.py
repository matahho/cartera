import zoneinfo
from datetime import datetime

from django.conf import settings
from django.db.models import Sum
from django.forms import NullBooleanField
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from actions.buys.models import Buy
from actions.models import BaseAction
from actions.security_deposits.models import SecurityDeposit
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.analyzer.repository.mongo import SecurityAnalyzerMongoRepository
from securities.api.v1.serializers import (
    SecuritySerializer,
)
from securities.models import (
    SecurityAggregation,
    Security,
)
from securities.performance_utils import get_security_performance_for_a_datetime
from securities.price_v2 import Price


class SecurityViewSet(BasePortfolioViewMixin, GenericViewSet, ListModelMixin):
    serializer_class = SecuritySerializer
    queryset = SecurityAggregation.objects.all().select_related(
        'security_performance',
        'security',
    )
    lookup_field = 'security__enigma_id'
    target_date_kwarg = 'target_date'
    include_sold_securities_kwarg = 'include_sold'

    def _get_date(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None or date == timezone.now().date():
            date = timezone.now().date()
        else:
            date = datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return date

    def _get_datetime(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None or date == timezone.now().date():
            target_datetime = timezone.now()
        else:
            target_datetime = get_timezone_adjusted_max_datetime_of_a_date(date)
        return target_datetime

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='include_sold',
                location=OpenApiParameter.QUERY,
                description='Add sold securities',
                required=False,
                type=bool,
            ),
        ],
    )
    def list(self, request, *args, **kwargs):
        date = self._get_date()
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        price = Price()
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], date
            )
            item['yesterday_price'] = price.get_yesterday_price_of_security_for_a_date(
                item['id'], date
            )
        response_data = sorted(
            response_data, key=lambda x: x['performance']['value'], reverse=True
        )
        return Response(response_data)

    def get_queryset(self):
        if self.target_date_kwarg in self.request.GET:
            return self.get_queryset_for_a_date(self._get_datetime())
        return self.get_queryset_for_a_date(timezone.now())

    def get_queryset_for_a_date(self, target_datetime):
        owned_stocks_dict = SecurityAggregation.get_traded_stocks_for_a_datetime(
            datetime=target_datetime,
            filter_kwargs={'portfolio': self.request.portfolio},
            include_sold=self._include_sold(),
        )

        owned_stocks_security_objs = Security.objects.filter(
            enigma_id__in=owned_stocks_dict.keys()
        )

        owned_stocks_security_objs = {
            item.enigma_id: item for item in owned_stocks_security_objs
        }
        total_spent = self._get_total_spent(
            security_ids=[
                security.id for security in owned_stocks_security_objs.values()
            ],
            target_datetime=target_datetime,
        )
        snapshot_dict = self._get_snapshots(target_datetime)
        security_performances = [
            get_security_performance_for_a_datetime(
                self.request.portfolio,
                security,
                target_datetime,
                total_volume=owned_stocks_dict[enigma_id],
                snapshot=snapshot_dict.get(enigma_id),
                total_spent=total_spent.get(security.id, 0),
            )
            for enigma_id, security in owned_stocks_security_objs.items()
        ]

        aggregations = [
            security_performance.security_aggregation
            for security_performance in security_performances
        ]

        return aggregations

    def _include_sold(self):
        return (
            self.include_sold_securities_kwarg in self.request.GET
            and NullBooleanField().to_python(
                self.request.GET[self.include_sold_securities_kwarg]
            )
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'datetime': self._get_datetime()})
        return context

    def _get_snapshots(self, target_datetime):
        latest_action = (
            BaseAction.objects.filter(
                portfolio=self.request.portfolio, datetime__lte=target_datetime
            )
            .order_by('-created')
            .first()
        )
        if latest_action:
            min_rehydration_datetime = latest_action.created
        else:
            min_rehydration_datetime = datetime(
                1, 1, 1, 0, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

        last_deletion_time = self.request.portfolio.last_action_deletion_datetime
        if last_deletion_time:
            min_rehydration_datetime = max(
                [min_rehydration_datetime, last_deletion_time]
            )
        snapshots_dict = (
            SecurityAnalyzerMongoRepository().get_all_latest_snapshots_of_a_portfolio(
                max_datetime=target_datetime,
                min_rehydration_datetime=min_rehydration_datetime,
                portfolio=self.request.portfolio,
            )
        )

        return snapshots_dict

    def _get_total_spent(self, security_ids, target_datetime):
        bought_value = (
            Buy.objects.filter(
                portfolio=self.request.portfolio,
                datetime__lte=target_datetime,
                security_id__in=security_ids,
            )
            .order_by('security_id')
            .values('security_id')
            .annotate(total_spent=Sum('total_value'))
            or []
        )

        deposit_value = (
            SecurityDeposit.objects.filter(
                portfolio=self.request.portfolio,
                datetime__lte=target_datetime,
                security_id__in=security_ids,
            )
            .order_by('security_id')
            .values('security_id')
            .annotate(total_spent=Sum('total_paid_amount'))
            or []
        )
        data = {}
        for item in [*bought_value, *deposit_value]:
            data[item['security_id']] = (
                data.get(item['security_id'], 0) + item['total_spent']
            )
        return data

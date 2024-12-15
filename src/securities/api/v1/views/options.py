import datetime

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.price_v2 import Price
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.api.v1.serializers.option_analyzer import OptionAnalyzerSerializer
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices


class PortfolioOptionsListAPIView(BasePortfolioViewMixin, GenericAPIView):
    serializer_class = OptionAnalyzerSerializer
    option_filter = Q(
        security__security_type__in=[
            SecurityTypeChoices.OPTION,
            SecurityTypeChoices.INSURER_OPTION,
        ]
    )
    target_date_kwarg = 'target_date'

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='target_date',
                location=OpenApiParameter.QUERY,
                description='Filter for a specific date',
                required=False,
                type=str,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        price = Price()
        for item in response_data:
            item['close_price'] = price.get_price_of_security_for_a_date(
                item['id'], self.get_target_datetime().date()
            )
        response_data = sorted(response_data, key=lambda x: x['value'], reverse=True)
        return Response(response_data)

    def get_target_date_str(self):
        if (
            self.target_date_kwarg in self.request.GET
            and self.request.GET[self.target_date_kwarg]
        ):
            return self.request.GET[self.target_date_kwarg]
        return None

    def get_target_datetime(self):
        target_date_str = self.get_target_date_str()
        if target_date_str:
            return get_timezone_adjusted_max_datetime_of_a_date(target_date_str)
        return timezone.now()

    def get_queryset(self):
        target_datetime = self.get_target_datetime()
        security_changes = (
            SecurityChange.objects.filter(
                self.option_filter,
                datetime__lte=target_datetime,
                portfolio=self.request.portfolio,
            )
            .distinct('security')
            .select_related('security')
            .prefetch_related('security__option_detail')
        )

        owned_options = [change.security for change in security_changes]

        option_analyzers = [
            PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=self.request.portfolio,
            )
            for security in owned_options
        ]
        for analyzer in option_analyzers:
            analyzer.calculate_all()
        return option_analyzers

    def get_serializer_context(self):
        target_date = timezone.now().date()
        target_date_str = self.get_target_date_str()
        if target_date_str:
            target_date = datetime.datetime.strptime(
                target_date_str, settings.DATE_STR_FORMAT
            ).date()
        context = super().get_serializer_context()

        context.update({'target_date': target_date})
        return context

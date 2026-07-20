from django.utils import timezone
from rest_framework.generics import ListAPIView

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.view_mixins import BasePortfolioViewMixin
from securities.api.v1.serializers.security import BrokerAssetsSerializer
from securities.reports.brokers_assets.security_per_broker import (
    SecurityPerBrokerReport,
)


class PortfolioBrokersAssetsListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = BrokerAssetsSerializer
    target_date_kwarg = 'target_date'

    def get_queryset(self):
        return SecurityPerBrokerReport(
            portfolio=self.request.portfolio,
            target_datetime=self._get_target_datetime(),
        ).get_report()

    def _get_target_datetime(self):
        date_str = self.request.GET.get(self.target_date_kwarg, None)
        if date_str is None:
            return timezone.now()

        return get_timezone_adjusted_max_datetime_of_a_date(date_str)

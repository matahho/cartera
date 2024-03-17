from django.utils import timezone
from rest_framework.generics import CreateAPIView, RetrieveAPIView

from portfolios.api.v1.serializers.preferences import PortfolioPreferencesSerializer
from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.preferences_utils import get_portfolio_preferences
from portfolios.view_mixins import BasePortfolioViewMixin


class PortfolioPreferenceCreateRetrieveAPIView(
    BasePortfolioViewMixin, CreateAPIView, RetrieveAPIView
):
    serializer_class = PortfolioPreferencesSerializer
    queryset = PortfolioPreferencesLog.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_object(self):
        return get_portfolio_preferences(
            portfolio=self.request.portfolio, date=timezone.now().date()
        )

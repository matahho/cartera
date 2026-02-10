from rest_framework.generics import ListCreateAPIView
from portfolios.api.v1.serializers.fiscal_year import PortfolioFiscalYearSerializer
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.view_mixins import BasePortfolioViewMixin


class PortfolioFiscalYearAPIView(
    BasePortfolioViewMixin,
    ListCreateAPIView,
):
    serializer_class = PortfolioFiscalYearSerializer
    queryset = PortfolioFiscalYear.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

from rest_framework.mixins import (
    CreateModelMixin,
    DestroyModelMixin,
    ListModelMixin,
    UpdateModelMixin,
)
from rest_framework.viewsets import GenericViewSet

from portfolios.api.v1.serializers.fiscal_year import PortfolioFiscalYearSerializer
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.view_mixins import BasePortfolioViewMixin


class PortfolioFiscalYearViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    ListModelMixin,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = PortfolioFiscalYearSerializer
    queryset = PortfolioFiscalYear.objects.all().order_by('-end_date')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

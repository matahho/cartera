from rest_framework.mixins import CreateModelMixin, DestroyModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet
from actions.income.api.v1.serializers import IncomeSerializer
from actions.income.models import Income
from portfolios.view_mixins import BasePortfolioViewMixin


class IncomeViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = IncomeSerializer
    queryset = Income.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

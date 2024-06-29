from rest_framework.generics import CreateAPIView
from actions.api.v1.serializers.bulk_deposit_serializers import BulkDepositSerializer
from portfolios.view_mixins import BasePortfolioViewMixin


class BulkDepositCreateAPIView(BasePortfolioViewMixin, CreateAPIView):
    serializer_class = BulkDepositSerializer

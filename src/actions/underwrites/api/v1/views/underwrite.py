from rest_framework.viewsets import GenericViewSet
from actions.underwrites.api.v1.serializers import UnderwriteConversionSerializer
from actions.underwrites.models import UnderwriteConversion
from portfolios.view_mixins import BasePortfolioViewMixin


class UnderwriteViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
):
    serializer_class = UnderwriteConversionSerializer
    queryset = (
        UnderwriteConversion.objects.all()
        .select_related('underwrite_security')
        .select_related('underlying_asset')
    )
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

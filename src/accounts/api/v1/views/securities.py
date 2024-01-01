from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.adapters import PortfolioManagerSecurityAdapter
from securities.api.v1.serializers.security import (
    SecurityForPortfolioManagerPerformanceSerializer,
)
from securities.models import SecurityAggregation


class PortfolioManagerSecurityAPIView(GenericAPIView):
    serializer_class = SecurityForPortfolioManagerPerformanceSerializer

    def get(self, request, *args, **kwargs):
        owned_security_aggregations = (
            SecurityAggregation.objects.filter(
                portfolio__portfolio_manager=self.request.user,
            )
            .distinct('security')
            .only('security')
        )

        serializer = self.get_serializer(
            [
                PortfolioManagerSecurityAdapter(self.request.user, aggregation.security)
                for aggregation in owned_security_aggregations
            ],
            many=True,
        )

        return Response(serializer.data)

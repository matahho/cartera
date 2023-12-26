from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from accounts.api.v1.serializers.statistics import PortfolioManagerStatisticsSerializer


class PortfolioManagerStatisticsAPIView(GenericAPIView):
    serializer_class = PortfolioManagerStatisticsSerializer

    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(data={})
        serializer.is_valid()
        return Response(serializer.data)

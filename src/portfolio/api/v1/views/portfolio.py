from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from portfolio.api.v1.serializers import PortfolioSerializer
from portfolio.models import Portfolio


class PortfolioViewSet(ModelViewSet):
    serializer_class = PortfolioSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(user_id=self.request.user.id)

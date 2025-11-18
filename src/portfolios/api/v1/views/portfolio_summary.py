from rest_framework.generics import ListAPIView
from accounts.permissions import IPPermission
from accounts.auth import EnigmaAPIKeyAuthentication
from portfolios.models.portfolio import Portfolio
from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from django.db.models import Q
from django.conf import settings


class UserPortfoliosListAPIView(ListAPIView):
    authentication_classes = [EnigmaAPIKeyAuthentication]
    permission_classes = [IPPermission]
    allowed_ips = settings.ENIGMA_ALLOWED_IPS
    serializer_class = PortfolioMinimalSerializer

    def get_queryset(self):
        enigma_id = self.kwargs['enigma_id']
        return (
            Portfolio.objects.filter(user_accesses__user__enigma_id=enigma_id)
            .filter(
                Q(user_accesses__has_view_access=True)
                | Q(user_accesses__has_edit_access=True)
            )
            .distinct()
        )

from rest_framework.generics import ListAPIView
from accounts.permissions import IPPermission
from accounts.auth import EnigmaAPIKeyAuthentication
from portfolios.models.portfolio import Portfolio
from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from django.db.models import Q
from django.conf import settings
from portfolios.api.v1.serializers.enigma_id import EnigmaIDSerializer
from accounts.models.user import User
from django.shortcuts import get_object_or_404


class UserPortfoliosListAPIView(ListAPIView):
    authentication_classes = [EnigmaAPIKeyAuthentication]
    permission_classes = [IPPermission]
    allowed_ips = settings.ENIGMA_ALLOWED_IPS
    serializer_class = PortfolioMinimalSerializer

    def list(self, request, *args, **kwargs):
        serializer = EnigmaIDSerializer(data=self.kwargs)
        serializer.is_valid(raise_exception=True)
        enigma_id = serializer.validated_data['enigma_id']

        get_object_or_404(User, enigma_id=enigma_id)

        return super().list(request, *args, **kwargs)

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

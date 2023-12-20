from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from portfolios.models import Portfolio


class IsManagerOfThePortfolio(IsAuthenticated):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False

        if not view.kwargs.get('portfolio_uuid'):
            raise AttributeError(
                'portfolio_uuid does not exist in view kwargs, probably used unsuitable permission in view'
            )
        queryset = Portfolio.objects.select_related('portfolio_manager')
        request.portfolio = get_object_or_404(
            queryset, uuid=view.kwargs.get('portfolio_uuid')
        )

        return request.portfolio.portfolio_manager == request.user

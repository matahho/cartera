from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from portfolios.models import Portfolio
from portfolios.models.portfolio import PortfolioAccess


def _has_edit_access(user, portfolio):
    return PortfolioAccess.objects.filter(
        portfolio=portfolio, user=user, has_edit_access=True
    ).exists()


def _has_view_access(user, portfolio):
    return PortfolioAccess.objects.filter(
        portfolio=portfolio, user=user, has_view_access=True
    ).exists()


class BaseAccessPortfolioPermission(IsAuthenticated):
    # DO NOT USE THIS MODEL DIRECTLY EVER, ONLY USE DESCENDANT OF THIS CLASS
    def has_permission(self, request, view):
        has_permission = super().has_permission(request, view)
        if not view.kwargs.get('portfolio_uuid'):
            raise AttributeError(
                'portfolio_uuid does not exist in view kwargs, probably used unsuitable permission in view'
            )
        queryset = Portfolio.objects.select_related('portfolio_manager')
        request.portfolio = get_object_or_404(
            queryset, uuid=view.kwargs.get('portfolio_uuid')
        )
        request.portfolio_access = get_object_or_404(
            PortfolioAccess, user=request.user, portfolio=request.portfolio
        )
        return has_permission


class HasPortfolioViewAccess(BaseAccessPortfolioPermission):
    def has_permission(self, request, view):
        has_permission = super().has_permission(request, view)
        return has_permission and _has_view_access(
            portfolio=request.portfolio, user=request.user
        )


class HasPortfolioEditAccess(BaseAccessPortfolioPermission):
    def has_permission(self, request, view):
        has_permission = super().has_permission(request, view)
        return has_permission and _has_edit_access(
            portfolio=request.portfolio, user=request.user
        )


class HasCorrectPortfolioAccess(BaseAccessPortfolioPermission):
    def has_permission(self, request, view):
        has_permission = super().has_permission(request, view)
        if request.method in ['GET', 'OPTION']:
            return has_permission and _has_view_access(
                portfolio=request.portfolio, user=request.user
            )
        return has_permission and _has_edit_access(
            portfolio=request.portfolio, user=request.user
        )


class IsManagerOfThePortfolio(IsAuthenticated):
    # TODO deprecated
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

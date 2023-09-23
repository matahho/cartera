from rest_framework.permissions import IsAuthenticated

from portfolio.models import Portfolio


class IsManagerOfThePortfolio(IsAuthenticated):
    def has_object_permission(self, request, view, obj: Portfolio):
        return request.user == obj.portfolio_manager

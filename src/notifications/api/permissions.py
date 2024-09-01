from accounts.permissions import HasCarteraAccess
from notifications.models import PortfolioNotification


class NotificationMotificationPermission(HasCarteraAccess):
    def has_object_permission(self, request, view, obj: PortfolioNotification):
        return obj.portfolio.portfolio_manager == request.user

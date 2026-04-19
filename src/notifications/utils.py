from notifications.models import UserNotification
from portfolios.utils import get_list_of_users_with_portfolio_access


def create_notifications_for_all_users_of_portfolio(portfolio, content):
    users = get_list_of_users_with_portfolio_access(portfolio=portfolio)

    notifications = [
        UserNotification(user=user, portfolio=portfolio, content=content)
        for user in users
    ]

    UserNotification.objects.bulk_create(notifications)

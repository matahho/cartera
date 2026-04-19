import pytest
from rest_framework.reverse import reverse

from notifications.models import UserNotification
from notifications.utils import create_notifications_for_all_users_of_portfolio
from portfolios.models.portfolio import PortfolioAccess
from portfolios.utils import get_list_of_users_with_portfolio_access


class TestNotificationsAccess:
    notifications_url_name = 'accounts:notifications:notifications-list'

    @pytest.mark.django_db
    def test_userHasAccessToAPortfolioAndSomeNotificationsCreated_portfolioAccessIsRevoked_userNotificationNotCreated(
        self,
        api_client_with_auth_header,
        single_portfolio,
        single_portfolio_multiple_users,
        user,
    ):
        portfolio_access_object = PortfolioAccess.objects.filter(
            user=user, portfolio=single_portfolio
        ).first()
        portfolio_access_object.has_edit_access = False
        portfolio_access_object.has_view_access = False
        portfolio_access_object.save()

        create_notifications_for_all_users_of_portfolio(
            portfolio=single_portfolio, content='Hi!'
        )

        assert user not in get_list_of_users_with_portfolio_access(single_portfolio)

        response = api_client_with_auth_header.get(reverse(self.notifications_url_name))
        assert response.json()['count'] == 0
        assert UserNotification.objects.filter(user=user).exists() is False

        portfolio_access_object = PortfolioAccess.objects.filter(
            user=user, portfolio=single_portfolio
        ).first()
        portfolio_access_object.has_edit_access = True
        portfolio_access_object.has_view_access = True
        portfolio_access_object.save()

        create_notifications_for_all_users_of_portfolio(
            portfolio=single_portfolio, content='Hi! Again'
        )

        assert user in get_list_of_users_with_portfolio_access(single_portfolio)
        response = api_client_with_auth_header.get(reverse(self.notifications_url_name))
        assert response.json()['count'] == 1
        assert UserNotification.objects.filter(user=user).exists() is True

from django.db.models import Q
from accounts.models import User


def get_list_of_users_with_portfolio_access(portfolio):
    return (
        User.objects.filter(portfolio_accesses__portfolio=portfolio)
        .filter(
            Q(portfolio_accesses__has_edit_access=True)
            | Q(portfolio_accesses__has_view_access=True)
        )
        .distinct()
    )

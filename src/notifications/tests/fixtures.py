import pytest
from model_bakery import baker


@pytest.fixture
def notifications_of_multiple_portfolios(portfolios):
    notifications = []
    for portfolio in portfolios:
        notifications.append(
            baker.make(
                'notifications.PortfolioNotification',
                portfolio=portfolio,
                id=portfolio.uuid,
                message=f'notification for portfolio {portfolio}',
            )
        )
    return notifications


@pytest.fixture
def notification(single_portfolio):
    notification = baker.make(
        'notifications.PortfolioNotification',
        portfolio=single_portfolio,
        id=single_portfolio.uuid,
        message=f'notification for portfolio {single_portfolio}',
    )

    return notification

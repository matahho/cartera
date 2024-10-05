import datetime

import pytest
from model_bakery import baker


@pytest.fixture
def notifications_of_multiple_portfolios(portfolios):
    notifications = []
    for i in range(len(portfolios)):
        notifications.append(
            baker.make(
                'notifications.PortfolioNotification',
                portfolio=portfolios[i],
                id=portfolios[i].uuid,
                content=f'notification for portfolio {portfolios[i]}',
                created=datetime.datetime(2023, 10, 10, 10, 10 + i, 10),
            )
        )
    return notifications


@pytest.fixture
def notification(single_portfolio):
    notification = baker.make(
        'notifications.PortfolioNotification',
        portfolio=single_portfolio,
        id=single_portfolio.uuid,
        content=f'notification for portfolio {single_portfolio}',
        created=datetime.datetime(2023, 10, 11, 10, 10, 10),
    )

    return notification

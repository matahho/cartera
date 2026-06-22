import datetime

import pytest
from model_bakery import baker


@pytest.fixture
def notifications_of_multiple_portfolios(portfolios, user):
    notifications = []
    for i in range(len(portfolios)):
        notifications.append(
            baker.make(
                'notifications.UserNotification',
                portfolio=portfolios[i],
                id=portfolios[i].uuid,
                user=user,
                content=f'notification for portfolio {portfolios[i]}',
                created=datetime.datetime(2023, 10, 10, 10, 10 + i, 10),
            )
        )
    return notifications


@pytest.fixture
def notification(single_portfolio, user):
    notification = baker.make(
        'notifications.UserNotification',
        portfolio=single_portfolio,
        id=single_portfolio.uuid,
        user=user,
        content=f'notification for portfolio {single_portfolio}',
        created=datetime.datetime(2023, 10, 11, 10, 10, 10),
    )

    return notification

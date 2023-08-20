import datetime
import pytest
from model_bakery import baker


@pytest.fixture
def securities():
    securities = []
    for i in range(10):
        security = baker.make('securities.Security', name=f'xxx{str(i)}')
        for j in range(1, 7):
            report_date = datetime.date(2023, 7, j)
            baker.make(
                'securities.MarketDataHistory',
                security=security,
                report_date=report_date,
                close_price=15000,
                last_price=20000,
                high_price=20000,
                low_price=10000,
                open_price=10000
            )
        securities.append(security)

    return securities

import csv
import datetime
import os
from unittest import mock

import pytest
from django.utils import timezone
from model_bakery import baker

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.withdrawals.models import Withdrawal
from portfolios.portfolio_analyzer import PortfolioAnalyzer
from securities.models import Security

security_prices = {}
security_a_id = 'sec-a'
security_b_id = 'sec-b'


@pytest.fixture()
def expected_nav():
    with open(f'{os.path.dirname(__file__)}/utils/expected-nav.csv') as csv_file:
        reader = csv.DictReader(csv_file)
        data = []
        for item in reader:
            data.append(item)
    return data


def set_security_prices():
    global security_prices
    with open(f'{os.path.dirname(__file__)}/utils/security-a-price.csv') as csv_file:
        reader = csv.DictReader(csv_file)
        data = []
        for item in reader:
            data.append(item)

        for item in data:
            security_prices[frozenset({item['date'], security_a_id})] = {
                'last_price': item['last'],
                'close_price': item['close'],
            }

    with open(f'{os.path.dirname(__file__)}/utils/security-b-price.csv') as csv_file:
        reader = csv.DictReader(csv_file)
        data = []
        for item in reader:
            data.append(item)

        for item in data:
            security_prices[frozenset({item['date'], security_b_id})] = {
                'last_price': item['last'],
                'close_price': item['close'],
            }


@pytest.fixture()
def security_a():
    return baker.make('securities.Security', enigma_id=security_a_id)


@pytest.fixture()
def security_b():
    return baker.make('securities.Security', enigma_id=security_b_id)


@pytest.fixture()
def actions(single_portfolio, security_a, security_b):
    actions = [
        Deposit(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1_000_000,
            issued_units=1_000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        ),
        Buy(
            portfolio=single_portfolio,
            security=security_a,
            price=23_088,
            volume=35_000,
            datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        ),
        Buy(
            portfolio=single_portfolio,
            security=security_b,
            price=4_818.528,
            volume=25_000,
            datetime=datetime.datetime(2023, 1, 11, 12, 0, 0),
        ),
        Sale(
            portfolio=single_portfolio,
            security=security_a,
            price=23_914,
            volume=10_800,
            datetime=datetime.datetime(2023, 1, 21, 12, 0, 0),
        ),
        Deposit(
            portfolio=single_portfolio,
            issuance_nav_per_unit=985_456,
            issued_units=3_045,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        ),
        Buy(
            portfolio=single_portfolio,
            security=security_a,
            price=20_840.133,
            volume=125_000,
            datetime=datetime.datetime(2023, 2, 12, 12, 0, 0),
        ),
        Withdrawal(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1_232_219,
            redeemed_units=500,
            datetime=datetime.datetime(2023, 2, 28, 12, 0, 0),
        ),
    ]
    action_map = {}
    for item in actions:
        date = item.datetime.date()
        if date in action_map.keys():
            action_map[date].append(item)
        else:
            action_map[date] = [item]
    return action_map


def mocked_live_price(self):
    global security_prices
    if len(security_prices) == 0:
        set_security_prices()
    key = frozenset({self.enigma_id, str(timezone.now().date())})
    item = security_prices.get(key)
    return float(item['last_price'])


class TestAllActions:
    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_apply_all_actions_and_check_nav(
        self,
        mocked_timezone,
        single_portfolio,
        actions,
        security_a,
        security_b,
        expected_nav,
    ):
        with mock.patch.object(
            Security, 'get_live_price', autospec=True
        ) as get_live_price:
            get_live_price.side_effect = mocked_live_price

            for item in expected_nav:
                mocked_timezone.return_value = datetime.datetime.combine(
                    datetime.datetime.strptime(item['date'], '%Y-%m-%d'),
                    datetime.time(12, 0, 0),
                )
                date = timezone.now().date()
                actions_to_do = actions.get(date, [])
                for action in actions_to_do:
                    action.save()
                analyzer = PortfolioAnalyzer(single_portfolio)
                assert int(item['nav_last'].replace(',', '')) == pytest.approx(
                    analyzer.nav_per_unit, abs=1e4
                )
                assert analyzer.units == int(item['units'].replace(',', ''))

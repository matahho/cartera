import csv
import datetime
import os
from unittest import mock

import pytest
from django.conf import settings
from model_bakery import baker

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.withdrawals.models import Withdrawal
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.models.security import SecurityTypeChoices
from portfolios.models import PortfolioStatistics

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
    global security_prices  # NoQA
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
    return baker.make(
        'securities.Security',
        enigma_id=security_a_id,
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture()
def security_b():
    return baker.make(
        'securities.Security',
        enigma_id=security_b_id,
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture()
def actions(single_portfolio, security_a, security_b):
    return [
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1_000_000,
            issued_units=1_000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        ),
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=security_a,
            inoperative_price=23_088,
            volume=35_000,
            total_value=35_000 * 23_088,
            datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
        ),
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=security_b,
            inoperative_price=4_818.528,
            volume=25_000,
            total_value=25_000 * 4_818.528,
            datetime=datetime.datetime(2023, 1, 11, 12, 0, 0),
        ),
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=security_a,
            inoperative_price=23_914,
            volume=10_800,
            total_value=10_800 * 23_914,
            datetime=datetime.datetime(2023, 1, 21, 12, 0, 0),
        ),
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=985_456,
            issued_units=3_045,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        ),
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=security_a,
            inoperative_price=20_840.133,
            volume=125_000,
            total_value=125_000 * 20_840.133,
            datetime=datetime.datetime(2023, 2, 12, 12, 0, 0),
        ),
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1_232_219,
            redeemed_units=500,
            datetime=datetime.datetime(2023, 2, 28, 12, 0, 0),
        ),
    ]


def mocked_fetch_price_of_a_security_for_a_date(self, security_enigma_id, date):
    global security_prices  # NoQA
    if len(security_prices) == 0:
        set_security_prices()
    key = frozenset({security_enigma_id, str(date)})
    item = security_prices.get(key, {})
    return float(item.get('last_price', 100))


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    mocked_fetch_price_of_a_security_for_a_date,
)
class TestAllActions:
    @pytest.mark.django_db()
    def test_apply_all_actions_and_check_nav(
        self,
        single_portfolio,
        actions,
        industry_one_security,
        security_b,
        expected_nav,
    ):
        for item in expected_nav:
            date = datetime.datetime.strptime(
                item['date'], settings.DATE_STR_FORMAT
            ).date()
            analyzer = PortfolioPerformanceAnalyzer(single_portfolio, target_date=date)
            analyzer.calculate_all()
            assert int(item['nav_last'].replace(',', '')) == pytest.approx(
                analyzer.nav_components.total_nav
                / (
                    analyzer.nav_components.units
                    or PortfolioStatistics.INITIAL_NAV_PER_UNIT
                ),
                abs=1e4,
            )
            assert analyzer.nav_components.units == int(item['units'].replace(',', ''))

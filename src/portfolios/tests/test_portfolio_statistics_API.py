import datetime
from unittest import mock
import pytest
import pytz
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from securities.models import Security
from securities.price_v2 import Price


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestPortfolioStatisticsAPI:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 250,
    )
    @pytest.mark.django_db()
    def test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned(
        self,
        snapshot,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        industries,
    ):
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    @mock.patch('django.utils.timezone.now')
    def test_portfolioHasASecurityWithNullIndustry_getStatisticsCalled_noErrorReturned(
        self,
        mocked_timezone,
        snapshot,
        portfolio_with_security_change_data,
        null_industry_security,
        api_client_with_auth_header,
        industries,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2024, 1, 2, 10, 50, 0, tzinfo=pytz.utc
        )
        Buy.objects.create_manual(
            portfolio=portfolio_with_security_change_data,
            security=null_industry_security,
            datetime=timezone.now() - datetime.timedelta(seconds=1),
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 100,
        )
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioWithZeroShareCountOfASecurityExists_statisticsAPICalled_securityWithoutRemainderIsNotIncluded(
        self,
        snapshot,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        determined_security,
        industries,
    ):
        Buy.objects.create_manual(
            portfolio=portfolio_with_security_change_data,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        Sale.objects.create_manual(
            portfolio=portfolio_with_security_change_data,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_securityHasNoPrice_statisticsAPICalled_nominalPriceUsedForCalculations(
        self,
        determined_security,
        single_portfolio,
        snapshot,
        api_client_with_auth_header,
        industries,
    ):
        with mock.patch(
            'securities.price_v2.Price.get_price_of_security_for_a_date',
            lambda z, x, y: None,
        ):
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                security=determined_security,
                datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
            )

            statistics_url = reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            response = api_client_with_auth_header.get(statistics_url)
            snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_securityDepositExists_statisticsAPICalled_correctDataReturned(
        self,
        determined_security,
        single_portfolio,
        snapshot,
        api_client_with_auth_header,
        industries,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=100,
            deposit_price=100,
            total_paid_amount=100 * 100,
            issuance_nav_per_unit=100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': single_portfolio.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithDataExists_statisticsAPICalledWithTargetDate_correctDataReturned(
        self,
        determined_security,
        single_portfolio,
        snapshot,
        api_client_with_auth_header,
        industries,
    ):
        target_date = datetime.date(2022, 12, 10)
        Price().set_cache_close_price_of_a_security_for_a_date(
            target_date, determined_security.enigma_id, 400
        )

        assert (
            Price().get_price_of_security_for_a_date(
                determined_security.enigma_id, target_date
            )
            == 400
        )

        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=1000,
            issued_units=2,
            datetime=datetime.datetime(2022, 12, 9, 13, 00, 00),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=100,
            deposit_price=100,
            total_paid_amount=100 * 100,
            issuance_nav_per_unit=100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        statistics_url = (
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?target_date={target_date}'
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)

        statistics_url = (
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?target_date={datetime.date(1990, 12, 10)}'
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    @pytest.mark.django_db()
    def test_portfolioWithStocksAndDerivatives_statisticsAPICalled_commissionApplyOnlyOnStocksNotDerivatives(
        self,
        single_portfolio,
        call_security_1100,
        determined_security,
        api_client_with_auth_header,
        snapshot,
        industries,
    ):
        Deposit.objects.create_manual(
            issuance_nav_per_unit=10_000,
            issued_units=10_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=100,
            volume=1_000,
            total_value=100_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert (
            response.json()['value_of_securities_minus_commission']
            == 300_000 - 100_000 * 0.0088
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    @pytest.mark.django_db()
    def test_portfolioWithPrefrenseces_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives(
        self,
        single_portfolio_with_preferences,
        call_security_1100,
        determined_security,
        api_client_with_auth_header,
        snapshot,
        industries,
    ):
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio_with_preferences,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=100,
            volume=1_000,
            total_value=100_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio_with_preferences,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio_with_preferences.uuid},
            )
        )

        assert (
            response.json()['value_of_securities_minus_commission']
            == 300_000 - 100_000 * Security.STOCK_SALE_DEFAULT_COMMISSION_RATE
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    @pytest.mark.django_db()
    def test_portfolioWithActionsExits_statisticsAPICalledWithZeroUnits_InitialNAVMinusCommissionPerUnitReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        determined_security,
        call_security_1100,
        snapshot,
        industries,
    ):
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=100,
            volume=1_000,
            total_value=100_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.json()['nav_minus_commission_per_unit'] == 10000
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    @pytest.mark.django_db()
    def test_portfolioWitExits_statisticsAPICalled_NAVMinusCommissionPerUnitReturnedCorrectly(
        self,
        determined_security,
        single_portfolio,
        snapshot,
        api_client_with_auth_header,
        industries,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=100,
            deposit_price=100,
            total_paid_amount=100 * 100,
            issuance_nav_per_unit=100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:statistics',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.json()['nav_minus_commission_per_unit'] == int(
            (10000 - 88) / 100
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: None,
    )
    @pytest.mark.django_db()
    def test_portfolioWithSomeStatistics_listAPICalledButNoPriceExistsInRedis_distributionCalculatedBasedOnNominalPrice(
        self,
        snapshot,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        industries,
    ):
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

import datetime
from unittest import mock
import pytest
import pytz
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from xtra.coin_and_usd_cache_service import CoinAndUSDData


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


@pytest.fixture(autouse=True)
def mocked_get_price_of_security_for_a_date():
    with mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 250,
    ) as _get_price_mock:
        yield _get_price_mock


class TestPortfolioAUMSummaryAPIView:
    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    @mock.patch(
        'portfolios.api.v1.views.portfolio_statistics.CoinAndUSDCacheService.get'
    )
    def test_portfolioWithTheAUM_APICalled_AUMSummaryReturned(
        self,
        mocked_coin_and_usd_cache,
        mocked_timezone,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        industries,
    ):
        coin_and_usd_data = CoinAndUSDData(
            free_usd=120, nima_usd=110, bahar_azadi_coin=1000
        )
        mocked_coin_and_usd_cache.return_value = coin_and_usd_data
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 2, 10, 50, 0, tzinfo=pytz.utc
        )

        aum_summary_url = reverse(
            'portfolios:aum-summary',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(aum_summary_url)
        assert response.status_code == status.HTTP_200_OK

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    @mock.patch(
        'portfolios.api.v1.views.portfolio_statistics.CoinAndUSDCacheService.get'
    )
    def test_portfolioHasASecurityWithNullIndustry_AUMSummaryAPICalled_noErrorReturned(
        self,
        mocked_coin_and_usd_cache,
        mocked_timezone,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        portfolio_with_security_change_data,
        null_industry_security,
        api_client_with_auth_header,
        industries,
    ):
        coin_and_usd_data = CoinAndUSDData(
            free_usd=120, nima_usd=110, bahar_azadi_coin=1000
        )
        mocked_coin_and_usd_cache.return_value = coin_and_usd_data
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 2, 10, 50, 0, tzinfo=pytz.utc
        )

        Buy.objects.create_manual(
            portfolio=portfolio_with_security_change_data,
            security=null_industry_security,
            datetime=timezone.now() - datetime.timedelta(seconds=1),
            inoperative_price=100,
            volume=1000,
            total_value=1000 * 100,
        )
        aum_summary_url = reverse(
            'portfolios:aum-summary',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client_with_auth_header.get(aum_summary_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_userDoesNotHaveAccessToPortfolio_AUMSummaryAPICalled_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        aum_summary_url = reverse(
            'portfolios:aum-summary',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.get(aum_summary_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_portfolioWithDataExists_AUMSummaryAPICalledWithTargetDate_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        industries,
    ):
        target_date = datetime.date(2023, 1, 2)

        aum_summary_url = (
            reverse(
                'portfolios:aum-summary',
                kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
            )
            + f'?target_date={target_date}'
        )
        response = api_client_with_auth_header.get(aum_summary_url)
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    @mock.patch(
        'portfolios.api.v1.views.portfolio_statistics.CoinAndUSDCacheService.get'
    )
    def test_differentDataForTargetDateUSDAndPrevDateUSDExists_AUMSummaryAPICalled_AUMSummaryReturnedCorrectly(
        self,
        mocked_coin_and_usd_cache,
        mocked_timezone,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        portfolio_with_security_change_data,
        api_client_with_auth_header,
        industries,
    ):
        target_date_coin_and_usd_data = CoinAndUSDData(
            free_usd=120, nima_usd=110, bahar_azadi_coin=1000
        )
        prev_date_coin_and_usd_data = CoinAndUSDData(
            free_usd=100, nima_usd=90, bahar_azadi_coin=900
        )
        mocked_coin_and_usd_cache.side_effect = [
            target_date_coin_and_usd_data,
            prev_date_coin_and_usd_data,
        ]
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 2, 10, 50, 0, tzinfo=pytz.utc
        )
        aum_summary_url = reverse(
            'portfolios:aum-summary',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(aum_summary_url)
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

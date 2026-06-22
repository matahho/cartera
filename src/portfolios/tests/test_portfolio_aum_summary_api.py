import datetime
from unittest import mock

import pytest
import pytz
from django.utils import timezone
from django.utils.timezone import make_aware
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from portfolios.models import PortfolioStatistics
from securities.models import SecurityChange
from xtra.coin_and_usd_cache_service import CoinAndUSDData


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

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.api.v1.views.portfolio_statistics.CoinAndUSDCacheService.get'
    )
    def test_multiplePortfoliosWithTheAUMExists_APICalled_AUMSummaryReturned(
        self,
        mocked_coin_and_usd_cache,
        snapshot,
        api_client_with_auth_header,
        portfolios,
        industry_one_security,
        dummy_action,
    ):
        coin_and_usd_data = CoinAndUSDData(
            free_usd=120, nima_usd=110, bahar_azadi_coin=1000
        )
        mocked_coin_and_usd_cache.return_value = coin_and_usd_data
        for i, portfolio in enumerate(portfolios):
            SecurityChange.objects.create(
                security=industry_one_security,
                volume_change=1000,
                is_tradable=True,
                portfolio=portfolio,
                action=dummy_action,
                datetime=make_aware(datetime.datetime(2023, 1, 1, 13, 00, 00)),
            )
            PortfolioStatistics.objects.create(
                portfolio=portfolio,
                date=datetime.date(2022, 1, 1) + datetime.timedelta(days=i),
                units=100,
                total_nav=1000 * (1 + i * 0.01) * 100,
                total_nav_minus_commission=1000 * (1 + i * 0.01) * 100,
                aum=1000 * (1 + i * 0.01),
                aum_minus_commission=1000 * (1 + i * 0.01),
                value_of_receivables=0,
                twrr=(1 + i * 0.01),
                mwrr=(1 + i * 0.01),
                average_capital=400 - 2 * i,
            )
        aum_summary_url = reverse(
            'portfolios:aum-summary',
            kwargs={'portfolio_uuid': portfolios[0].uuid},
        )
        response = api_client_with_auth_header.get(aum_summary_url)
        assert response.status_code == status.HTTP_200_OK

        snapshot.assert_match(response.content)

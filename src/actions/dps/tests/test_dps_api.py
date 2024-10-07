import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.dps.models import DPS


class TestDPSAPI:
    @pytest.mark.django_db()
    def test_dpsExists_deleteAPICalled_dpsDeleted(
        self, api_client_with_auth_header, snapshot, dps, single_portfolio
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:dps:dps-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': dps.uuid},
            )
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not DPS.objects.exists()

    @pytest.mark.django_db()
    def test_dpsExists_updateAPICalled_dpsUpdated(
        self, api_client_with_auth_header, snapshot, dps, single_portfolio
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:dps:dps-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': dps.uuid},
            ),
            data={
                'dividend_per_share': 4_000,
                'share_count': 2_000,
                'payday': '2023-09-09',
            },
        )
        snapshot.assert_match(response.content)
        assert DPS.objects.count() == 1
        dps = DPS.objects.first()
        assert dps.dividend_per_share == 4_000
        assert dps.get_dynamic_share_count() == 100
        assert dps.payday == datetime.date(2023, 9, 9)

    @pytest.mark.django_db()
    def test_dpsExistsAndUserIsNotOwnerOfPortfolio_deleteAndUpdateAPICalled_errorReturned(
        self, random_ass_api_client, single_portfolio, snapshot, dps
    ):
        response = random_ass_api_client.delete(
            reverse(
                'portfolios:dps:dps-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': dps.uuid},
            )
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert DPS.objects.count() == 1

        response = random_ass_api_client.patch(
            reverse(
                'portfolios:dps:dps-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': dps.uuid},
            ),
            data={'dividend_per_share': 4_000, 'share_count': 2_000},
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert DPS.objects.count() == 1
        dps = DPS.objects.first()
        assert dps.dividend_per_share == 2_000
        assert dps.get_dynamic_share_count() == 100

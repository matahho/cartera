import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse
from rest_framework import status


class TestKardexAPI:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_allActionsExists_kardexCalculated_correctDataCalculated(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
        determined_security,
        industry_one_security,
        put_security_900,
        fund_security,
        underwrite_security,
        snapshot,
    ):
        secs = [
            determined_security,
            industry_one_security,
            put_security_900,
            fund_security,
            underwrite_security,
        ]
        security_enigma_ids = [item.enigma_id for item in secs]
        start_date = datetime.date(2023, 1, 1).isoformat()
        end_date = datetime.date(2023, 3, 10).isoformat()

        payload = {
            'start_date': start_date,
            'end_date': end_date,
            'security_ids': security_enigma_ids,
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:kardex',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=payload,
            format='json',
        )
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

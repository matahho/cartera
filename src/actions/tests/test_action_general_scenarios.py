import uuid
from datetime import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse


class TestActionGeneralScenarios:
    @pytest.mark.django_db()
    def test_createAction_portfolioNotValid_notFound(self, api_client_with_auth_header):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:deposit:deposit-list',
                kwargs={
                    'portfolio_uuid': uuid.uuid4(),
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

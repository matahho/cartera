import datetime

import pytest
from model_bakery import baker
from rest_framework.reverse import reverse

from action_importers.ddn.models import DDNImportStatusChoices


class TestDDNImportRequestAPI:
    @pytest.mark.django_db
    def test_ddnRequestExists_listAPICalled_correctResponseReturned(
        self,
        ddn_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            id='c502ded7-7b1f-4e12-8350-542f022ce128',
            status=DDNImportStatusChoices.SUCCESS,
            created=datetime.datetime(2024, 1, 1, 12, 12, 15),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_ddnRequestExists_getAPICalled_correctResponseReturned(
        self,
        ddn_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'id': ddn_import_request.id,
                },
            )
        )
        snapshot.assert_match(response.content)

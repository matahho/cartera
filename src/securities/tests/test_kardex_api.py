import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.models.portfolio import PortfolioAccess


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
                'portfolios:securities:kardex-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=payload,
            format='json',
        )
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_readOnlyPortfolioAccess_callKardexPost_correctDataCalculated(
        self,
        api_client_with_auth_header,
        user,
        single_portfolio,
        all_actions,
        determined_security,
        industry_one_security,
        snapshot,
    ):
        access = PortfolioAccess.objects.get(portfolio=single_portfolio, user=user)
        access.has_edit_access = False
        access.has_view_access = True
        access.save()
        payload = {
            'start_date': datetime.date(2023, 1, 1).isoformat(),
            'end_date': datetime.date(2023, 3, 10).isoformat(),
            'security_ids': [
                determined_security.enigma_id,
                industry_one_security.enigma_id,
            ],
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:kardex-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=payload,
            format='json',
        )

        assert response.status_code == status.HTTP_200_OK
        assert snapshot == response.content

    @pytest.mark.django_db()
    def test_noPortfolioAccess_callKardexPost_errorReturned(
        self,
        api_client_with_auth_header,
        user,
        single_portfolio,
        all_actions,
        determined_security,
        industry_one_security,
        snapshot,
    ):
        access = PortfolioAccess.objects.get(portfolio=single_portfolio, user=user)
        access.has_edit_access = False
        access.has_view_access = False
        access.save()
        payload = {
            'start_date': datetime.date(2023, 1, 1).isoformat(),
            'end_date': datetime.date(2023, 3, 10).isoformat(),
            'security_ids': [
                determined_security.enigma_id,
                industry_one_security.enigma_id,
            ],
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:kardex-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=payload,
            format='json',
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert snapshot == response.content

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_kardexPDFExportAPICalled_correctResponseReturned(
        self, api_client_with_auth_header, securities, portfolio_with_owned_securities
    ):
        payload = {
            'start_date': datetime.date(2023, 1, 1).isoformat(),
            'end_date': datetime.date(2023, 3, 10).isoformat(),
            'security_ids': [security.enigma_id for security in securities[0:2]],
        }
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:kardex-pdf-export',
                kwargs={'portfolio_uuid': portfolio_with_owned_securities.uuid},
            ),
            data=payload,
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Kardex-Report-from-1401-10-11-to-1401-12-19.pdf"'
        )

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_kardexExcelExportAPICalled_correctResponseReturned(
        self, api_client_with_auth_header, securities, portfolio_with_owned_securities
    ):
        payload = {
            'start_date': datetime.date(2023, 1, 1).isoformat(),
            'end_date': datetime.date(2023, 3, 10).isoformat(),
            'security_ids': [security.enigma_id for security in securities[0:2]],
        }
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:kardex-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_owned_securities.uuid},
            ),
            data=payload,
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Kardex-Report-from-1401-10-11-to-1401-12-19.xlsx"'
        )

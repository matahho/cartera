import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy


def mocked_get_security_data(self=None):
    return [
        {
            'security_name': 'sec 1',
            'start_share_counts': 3430000,
            'start_cost': 9244512709,
            'end_share_counts': 5135188,
            'end_cost': 9244512709,
            'ownership_percentage': 9.422363302752293e-05,
            'start_value': 9628010000,
            'end_value': 10167672240,
            'end_capital': 54500000000,
            'end_price': 2000,
            'security_nominal_price': 1000,
            'end_break_even_price': 2000,
        },
        {
            'security_name': 'sec_2',
            'start_share_counts': 1560000,
            'start_cost': 30024065760,
            'end_share_counts': 1560000,
            'end_cost': 30024065760,
            'ownership_percentage': 0.0003087274886206214,
            'start_value': 62368800000,
            'end_value': 33696000000,
            'end_capital': 5053000000,
            'end_price': 2000,
            'security_nominal_price': 1000,
            'end_break_even_price': 2000,
        },
    ]


def mocked_market_history_data(sec_list, date):
    return {
        'an_id_is_here': {
            'close_price': 2000,
            'yesterday_price': None,
            'report_date': '2023-10-10',
            'shares_count': 1_000_000,
            'security_id': 'an_id_is_here',
        }
    }


class TestPortfolioCodalExportAPI:
    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.codal_exporter.PortfolioCodalReportGenerator.get_securities_data',
        mocked_get_security_data,
    )
    def test_portfolioWithDataExists_exportAPICalled_correctResponseReturned(
        self, snapshot, api_client_with_auth_header, single_portfolio
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?start_date=2024-10-10&end_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Codal-Export-from(1403-07-19)-to(1403-09-20).xlsx"'
        )

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.codal_exporter.PortfolioCodalReportGenerator.get_securities_data',
        mocked_get_security_data,
    )
    def test_userNotOwnerOfPortfolio_exportAPICalled_errorReturned(
        self, snapshot, random_ass_api_client, single_portfolio
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?start_date=2024-10-10&end_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.codal_exporter.PortfolioCodalReportGenerator.get_securities_data',
        mocked_get_security_data,
    )
    def test_portfolioExists_exportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?start_date=2024-10-10&end_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.codal_exporter.PortfolioCodalReportGenerator.get_securities_data',
        mocked_get_security_data,
    )
    def test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned(
        self, snapshot, api_client_with_auth_header, single_portfolio
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?end_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?start_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?end_date=2024-12-10&start_date='
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:portfolio-codal-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?end_date=&start_date=2024-10-10'
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)


class TestPortfolioCodalExporter:
    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, security_enigma_id, date: 100,
    )
    @mock.patch(
        'portfolios.codal_exporter.get_market_data_of_securities_for_a_date_from_core',
        mocked_market_history_data,
    )
    def test_portfolioWithOwnedSecuritiesExists_codalExporterCreated_correctDataCalculated(
        self, snapshot, determined_security, single_portfolio
    ):
        from portfolios.codal_exporter import PortfolioCodalReportGenerator

        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 10, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        exporter = PortfolioCodalReportGenerator(
            portfolio=single_portfolio,
            start_date=datetime.date(2024, 1, 2),
            end_date=datetime.date(2024, 2, 2),
        )
        data = exporter.get_securities_data()
        snapshot.assert_match(data)

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, security_enigma_id, date: 100,
    )
    @mock.patch(
        'portfolios.codal_exporter.get_market_data_of_securities_for_a_date_from_core',
    )
    def test_coreReturnNoneForASecurity_codalExporterCreated_correctDataCalculated(
        self, mocked_get_market_data, snapshot, determined_security, single_portfolio
    ):
        from portfolios.codal_exporter import PortfolioCodalReportGenerator

        mocked_get_market_data.return_value = {
            'an_id_is_here': {
                'close_price': None,
                'yesterday_price': None,
                'report_date': '2023-10-10',
                'shares_count': None,
                'security_id': 'an_id_is_here',
            }
        }

        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 10, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        exporter = PortfolioCodalReportGenerator(
            portfolio=single_portfolio,
            start_date=datetime.date(2024, 1, 2),
            end_date=datetime.date(2024, 2, 2),
        )
        data = exporter.get_securities_data()
        snapshot.assert_match(data)

    @pytest.mark.django_db()
    def test_portfolioOwningOutOfExchangeSecurities_getOwnedSecuritiesMethodCalled_outOfExchangeSecuritiesExcluded(
        self,
        determined_security,
        out_of_exchange_stock_security,
        out_of_exchange_fund_security,
        single_portfolio,
    ):
        from portfolios.codal_exporter import PortfolioCodalReportGenerator

        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 10, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        Buy.objects.create_manual(
            security=out_of_exchange_stock_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 5, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        Buy.objects.create_manual(
            security=out_of_exchange_fund_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 6, 12, 0, 0),
            inoperative_price=1500,
            volume=10_000,
            total_value=1500 * 10_000,
        )
        exporter = PortfolioCodalReportGenerator(
            portfolio=single_portfolio,
            start_date=datetime.date(2024, 1, 2),
            end_date=datetime.date(2024, 2, 2),
        )
        securities = exporter.get_owned_securities_in_interval()
        assert len(securities) == 1
        assert securities[0] == determined_security

import datetime
from unittest import mock

import pytest
from django.utils.timezone import make_aware
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale
from securities.reports.ptd_trades.ptd_trades import AggregatePTDTradesChoices


class TestPTDTradesAPI:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_simpleBuyAndSalesExists_ptdTradesAPICalledWithAggregateByAsset_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 7, 15, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a1d64a9bf3db',
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:ptd-trades',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'aggregate_by': AggregatePTDTradesChoices.SECURITY,
                'start_date': '2023-01-01',
                'end_date': '2023-01-31',
                'security_ids': [determined_security.enigma_id],
            },
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    @pytest.mark.parametrize(
        'aggregate_by',
        [
            AggregatePTDTradesChoices.DAY,
            AggregatePTDTradesChoices.ORDER,
            AggregatePTDTradesChoices.SECURITY,
        ],
    )
    def test_multipleBuyAndSalesExists_callPTDTradesAPIAggregateByDifferentTypes_correctDataCalculated(
        self,
        aggregate_by,
        api_client_with_auth_header,
        single_portfolio,
        securities,
        snapshot,
    ):
        for sec in securities:
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=20,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=1,
                bourse_retail_trades_commission_amount=1,
                central_depository_commission_amount=1,
                IT_management_commission_amount=1,
                bourse_supervision_commission_amount=1,
                rayan_commission_amount=1,
                tax_commission_amount=1,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=2,
                bourse_retail_trades_commission_amount=2,
                central_depository_commission_amount=2,
                IT_management_commission_amount=2,
                bourse_supervision_commission_amount=2,
                rayan_commission_amount=2,
                tax_commission_amount=2,
            )
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=10,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=3,
                bourse_retail_trades_commission_amount=3,
                central_depository_commission_amount=3,
                IT_management_commission_amount=3,
                bourse_supervision_commission_amount=3,
                rayan_commission_amount=3,
                tax_commission_amount=3,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=5,
                bourse_retail_trades_commission_amount=5,
                central_depository_commission_amount=5,
                IT_management_commission_amount=5,
                bourse_supervision_commission_amount=5,
                rayan_commission_amount=5,
                tax_commission_amount=5,
            )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:ptd-trades',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'aggregate_by': aggregate_by,
                'start_date': '2023-01-01',
                'end_date': '2023-01-31',
                'security_ids': [sec.enigma_id for sec in securities],
            },
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    @pytest.mark.parametrize(
        'missing_input',
        [
            'start_date',
            'end_date',
            'security_ids',
            'aggregate_by',
        ],
    )
    def test_multipleBuyAndSalesExists_callPTDTradesWithMissingInputs_errorReturned(
        self,
        missing_input,
        api_client_with_auth_header,
        single_portfolio,
        securities,
        snapshot,
    ):
        for sec in securities:
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=20,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=1,
                bourse_retail_trades_commission_amount=1,
                central_depository_commission_amount=1,
                IT_management_commission_amount=1,
                bourse_supervision_commission_amount=1,
                rayan_commission_amount=1,
                tax_commission_amount=1,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=2,
                bourse_retail_trades_commission_amount=2,
                central_depository_commission_amount=2,
                IT_management_commission_amount=2,
                bourse_supervision_commission_amount=2,
                rayan_commission_amount=2,
                tax_commission_amount=2,
            )
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=10,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=3,
                bourse_retail_trades_commission_amount=3,
                central_depository_commission_amount=3,
                IT_management_commission_amount=3,
                bourse_supervision_commission_amount=3,
                rayan_commission_amount=3,
                tax_commission_amount=3,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=5,
                bourse_retail_trades_commission_amount=5,
                central_depository_commission_amount=5,
                IT_management_commission_amount=5,
                bourse_supervision_commission_amount=5,
                rayan_commission_amount=5,
                tax_commission_amount=5,
            )
        data = {
            'aggregate_by': AggregatePTDTradesChoices.SECURITY,
            'start_date': '2023-01-01',
            'end_date': '2023-01-31',
            'security_ids': [sec.enigma_id for sec in securities],
        }
        data.pop(missing_input)
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:ptd-trades',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=data,
        )
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_userDoesNotOwnSecurity_callPTDTrades_emptyResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        determined_security,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:securities:ptd-trades',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'aggregate_by': AggregatePTDTradesChoices.SECURITY,
                'start_date': '2023-01-01',
                'end_date': '2023-01-31',
                'security_ids': [determined_security.enigma_id],
            },
        )
        snapshot.assert_match(response.content)
